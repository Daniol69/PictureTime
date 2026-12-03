#include "dng_writer.h"

#include <fcntl.h>
#include <tiffio.h>
#include <unistd.h>

#include <cerrno>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <string>
#include <vector>

namespace pt {
namespace {

using M3 = std::array<double, 9>;

M3 mul(const M3& a, const M3& b) {
  M3 r{};
  for (int i = 0; i < 3; ++i)
    for (int j = 0; j < 3; ++j)
      for (int k = 0; k < 3; ++k) r[i * 3 + j] += a[i * 3 + k] * b[k * 3 + j];
  return r;
}

M3 inverse(const M3& m) {
  const double det = m[0] * (m[4] * m[8] - m[5] * m[7]) - m[1] * (m[3] * m[8] - m[5] * m[6]) +
                     m[2] * (m[3] * m[7] - m[4] * m[6]);
  if (std::fabs(det) < 1e-12) throw std::runtime_error("colour matrix is singular");
  const double d = 1.0 / det;
  return {(m[4] * m[8] - m[5] * m[7]) * d, (m[2] * m[7] - m[1] * m[8]) * d, (m[1] * m[5] - m[2] * m[4]) * d,
          (m[5] * m[6] - m[3] * m[8]) * d, (m[0] * m[8] - m[2] * m[6]) * d, (m[2] * m[3] - m[0] * m[5]) * d,
          (m[3] * m[7] - m[4] * m[6]) * d, (m[1] * m[6] - m[0] * m[7]) * d, (m[0] * m[4] - m[1] * m[3]) * d};
}

// Linear sRGB (D65) -> CIE XYZ.
constexpr M3 kSrgbToXyz = {0.4124564, 0.3575761, 0.1804375, 0.2126729, 0.7151522,
                           0.0721750, 0.0193339, 0.1191920, 0.9503041};

void cfa_pattern(BayerOrder order, uint8_t out[4]) {
  // 0 = red, 1 = green, 2 = blue
  static const uint8_t kPatterns[4][4] = {{0, 1, 1, 2}, {1, 0, 2, 1}, {1, 2, 0, 1}, {2, 1, 1, 0}};
  std::memcpy(out, kPatterns[static_cast<int>(order)], 4);
}

void unpack_line(const RawImage& img, uint32_t y, std::vector<uint16_t>& out) {
  const uint8_t* line = img.data + static_cast<size_t>(y) * img.stride;
  if (img.csi2_packed) {
    for (uint32_t x = 0; x + 1 < img.width + 1; x += 2) {
      const uint8_t* p = line + (x / 2) * 3;
      out[x] = static_cast<uint16_t>((p[0] << 4) | (p[2] & 0x0F));
      if (x + 1 < img.width) out[x + 1] = static_cast<uint16_t>((p[1] << 4) | (p[2] >> 4));
    }
  } else {
    std::memcpy(out.data(), line, img.width * sizeof(uint16_t));
  }
}

// TIFF/DNG packing for 12-bit samples: big-endian bit order, two pixels in three bytes,
// each row starting on a byte boundary.
void pack12(const std::vector<uint16_t>& px, uint32_t width, std::vector<uint8_t>& out) {
  size_t o = 0;
  for (uint32_t x = 0; x < width; x += 2) {
    const uint16_t a = px[x] & 0x0FFF;
    const uint16_t b = (x + 1 < width) ? (px[x + 1] & 0x0FFF) : 0;
    out[o++] = static_cast<uint8_t>(a >> 4);
    out[o++] = static_cast<uint8_t>(((a & 0x0F) << 4) | (b >> 8));
    if (x + 1 < width) out[o++] = static_cast<uint8_t>(b & 0xFF);
  }
}

void fsync_path(const std::string& path, int flags) {
  const int fd = ::open(path.c_str(), flags);
  if (fd < 0) throw std::runtime_error("open for fsync failed: " + path + ": " + std::strerror(errno));
  const int rc = ::fsync(fd);
  ::close(fd);
  if (rc != 0) throw std::runtime_error("fsync failed: " + path + ": " + std::strerror(errno));
}

std::string dir_of(const std::string& path) {
  const size_t slash = path.rfind('/');
  return slash == std::string::npos ? "." : (slash == 0 ? "/" : path.substr(0, slash));
}

// libtiff does not know the TIFF/EP CFA tags; register them once.
constexpr ttag_t kTagCfaRepeatPatternDim = 33421;
constexpr ttag_t kTagCfaPattern = 33422;
TIFFExtendProc g_parent_extender = nullptr;

void register_cfa_tags(TIFF* tif) {
  static const TIFFFieldInfo kInfo[] = {
      {kTagCfaRepeatPatternDim, 2, 2, TIFF_SHORT, FIELD_CUSTOM, 1, 0,
       const_cast<char*>("CFARepeatPatternDim")},
      {kTagCfaPattern, 4, 4, TIFF_BYTE, FIELD_CUSTOM, 1, 0, const_cast<char*>("CFAPattern")},
  };
  TIFFMergeFieldInfo(tif, kInfo, 2);
  if (g_parent_extender) g_parent_extender(tif);
}

void install_tag_extender() {
  static const bool installed = [] {
    g_parent_extender = TIFFSetTagExtender(register_cfa_tags);
    return true;
  }();
  (void)installed;
}

void write_tiff(const std::string& path, const RawImage& img, const DngMetadata& md) {
  install_tag_extender();
  TIFF* tif = TIFFOpen(path.c_str(), "w");
  if (!tif) throw std::runtime_error("cannot create " + path);
  struct Closer {
    TIFF* t;
    ~Closer() { if (t) TIFFClose(t); }
  } closer{tif};

  const uint8_t dng_version[4] = {1, 4, 0, 0};
  const uint8_t dng_backward[4] = {1, 1, 0, 0};
  const uint16_t cfa_dim[2] = {2, 2};
  uint8_t cfa[4];
  cfa_pattern(img.order, cfa);
  const auto cm = dng_color_matrix(md.ccm, md.colour_gains);
  const float neutral[3] = {1.0f / md.colour_gains[0], 1.0f, 1.0f / md.colour_gains[1]};
  const float black = static_cast<float>(md.black_level);
  const uint32_t white = (1u << img.bits) - 1;

  TIFFSetField(tif, TIFFTAG_SUBFILETYPE, 0);
  TIFFSetField(tif, TIFFTAG_IMAGEWIDTH, img.width);
  TIFFSetField(tif, TIFFTAG_IMAGELENGTH, img.height);
  TIFFSetField(tif, TIFFTAG_BITSPERSAMPLE, 12);  // packed: 25 % smaller than 16-bit, lossless
  TIFFSetField(tif, TIFFTAG_COMPRESSION, COMPRESSION_NONE);
  TIFFSetField(tif, TIFFTAG_PHOTOMETRIC, PHOTOMETRIC_CFA);
  TIFFSetField(tif, TIFFTAG_SAMPLESPERPIXEL, 1);
  TIFFSetField(tif, TIFFTAG_PLANARCONFIG, PLANARCONFIG_CONTIG);
  TIFFSetField(tif, TIFFTAG_ROWSPERSTRIP, 16);
  TIFFSetField(tif, TIFFTAG_MAKE, "PictureTime");
  TIFFSetField(tif, TIFFTAG_MODEL, "PT-1");
  TIFFSetField(tif, TIFFTAG_SOFTWARE, "picturetime");
  TIFFSetField(tif, TIFFTAG_DATETIME, md.datetime.c_str());
  TIFFSetField(tif, TIFFTAG_DNGVERSION, dng_version);
  TIFFSetField(tif, TIFFTAG_DNGBACKWARDVERSION, dng_backward);
  TIFFSetField(tif, TIFFTAG_UNIQUECAMERAMODEL, "PictureTime PT-1");
  TIFFSetField(tif, kTagCfaRepeatPatternDim, cfa_dim);
  TIFFSetField(tif, kTagCfaPattern, cfa);
  TIFFSetField(tif, TIFFTAG_COLORMATRIX1, 9, cm.data());
  TIFFSetField(tif, TIFFTAG_ASSHOTNEUTRAL, 3, neutral);
  TIFFSetField(tif, TIFFTAG_CALIBRATIONILLUMINANT1, 21);  // D65
  TIFFSetField(tif, TIFFTAG_BLACKLEVEL, 1, &black);
  TIFFSetField(tif, TIFFTAG_WHITELEVEL, 1, &white);
  TIFFSetField(tif, TIFFTAG_BASELINEEXPOSURE, static_cast<double>(std::log2(md.digital_gain)));
  TIFFSetField(tif, TIFFTAG_EXIFIFD, static_cast<uint64_t>(0));

  std::vector<uint16_t> row(img.width + 1);
  std::vector<uint8_t> packed((static_cast<size_t>(img.width) * 12 + 7) / 8);
  for (uint32_t y = 0; y < img.height; ++y) {
    unpack_line(img, y, row);
    pack12(row, img.width, packed);
    if (TIFFWriteScanline(tif, packed.data(), y, 0) < 0) throw std::runtime_error("write failed: " + path);
  }
  if (!TIFFWriteDirectory(tif)) throw std::runtime_error("directory write failed: " + path);

  // EXIF sub-directory, then patch its offset into IFD0.
  if (TIFFCreateEXIFDirectory(tif) != 0) throw std::runtime_error("exif directory failed");
  const double exposure_s = md.exposure_us / 1e6;
  const uint16_t iso = static_cast<uint16_t>(std::lround(100.0 * md.analogue_gain * md.digital_gain));
  TIFFSetField(tif, EXIFTAG_EXPOSURETIME, exposure_s);
  TIFFSetField(tif, EXIFTAG_ISOSPEEDRATINGS, 1, &iso);
  TIFFSetField(tif, EXIFTAG_DATETIMEORIGINAL, md.datetime.c_str());
  uint64_t exif_offset = 0;
  if (!TIFFWriteCustomDirectory(tif, &exif_offset)) throw std::runtime_error("exif write failed");
  if (!TIFFSetDirectory(tif, 0)) throw std::runtime_error("reopen IFD0 failed");
  TIFFSetField(tif, TIFFTAG_EXIFIFD, exif_offset);
  if (!TIFFRewriteDirectory(tif)) throw std::runtime_error("IFD0 rewrite failed");
}

}  // namespace

std::array<float, 9> dng_color_matrix(const std::array<float, 9>& ccm,
                                      const std::array<float, 2>& colour_gains) {
  M3 c{};
  for (int i = 0; i < 9; ++i) c[i] = ccm[i];
  const M3 wb = {colour_gains[0], 0, 0, 0, 1, 0, 0, 0, colour_gains[1]};
  const M3 cam_to_xyz = mul(mul(kSrgbToXyz, c), wb);
  const M3 xyz_to_cam = inverse(cam_to_xyz);
  std::array<float, 9> out{};
  for (int i = 0; i < 9; ++i) out[i] = static_cast<float>(xyz_to_cam[i]);
  return out;
}

void write_dng(const std::string& final_path, const RawImage& image, const DngMetadata& md) {
  const std::string tmp = final_path + ".tmp";
  try {
    write_tiff(tmp, image, md);
    fsync_path(tmp, O_RDONLY);
    if (std::rename(tmp.c_str(), final_path.c_str()) != 0)
      throw std::runtime_error("rename failed: " + final_path + ": " + std::strerror(errno));
    fsync_path(dir_of(final_path), O_RDONLY | O_DIRECTORY);
  } catch (...) {
    std::remove(tmp.c_str());
    throw;
  }
}

}  // namespace pt
