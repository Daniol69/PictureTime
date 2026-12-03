#pragma once
#include <array>
#include <cstdint>
#include <string>

namespace pt {

enum class BayerOrder { RGGB, GRBG, GBRG, BGGR };

struct RawImage {
  uint32_t width;
  uint32_t height;
  uint32_t stride;    // bytes per line
  BayerOrder order;
  int bits;           // 12
  bool csi2_packed;   // true: 2 px in 3 bytes; false: 16-bit LE per pixel
  const uint8_t* data;
};

struct DngMetadata {
  uint32_t exposure_us;
  float analogue_gain;
  float digital_gain;
  std::array<float, 2> colour_gains;  // R, B
  std::array<float, 9> ccm;           // row-major, camera RGB -> linear sRGB
  uint32_t black_level;               // in 12-bit units
  std::string datetime;               // "YYYY:MM:DD HH:MM:SS"
};

// DNG ColorMatrix1 (XYZ -> camera) = inverse(sRGB_to_XYZ * ccm * diag(gR, 1, gB)), row-major.
std::array<float, 9> dng_color_matrix(const std::array<float, 9>& ccm,
                                      const std::array<float, 2>& colour_gains);

// Writes final_path + ".tmp", fsyncs it, renames to final_path, fsyncs the
// directory. Throws std::runtime_error on failure and leaves no .tmp behind.
void write_dng(const std::string& final_path, const RawImage& image, const DngMetadata& md);

}  // namespace pt
