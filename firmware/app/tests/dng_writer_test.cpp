#include <gtest/gtest.h>

#include <cstdlib>
#include <filesystem>
#include <string>
#include <vector>

#include "dng_writer.h"

namespace fs = std::filesystem;

namespace {

fs::path temp_dir() {
  fs::path d = fs::temp_directory_path() / ("pt_dng_" + std::to_string(::getpid()) + "_" +
                                            ::testing::UnitTest::GetInstance()->current_test_info()->name());
  fs::remove_all(d);
  fs::create_directories(d);
  return d;
}

pt::DngMetadata base_md() {
  pt::DngMetadata md{};
  md.exposure_us = 8000;
  md.analogue_gain = 4.0f;
  md.digital_gain = 2.0f;
  md.colour_gains = {2.0f, 1.5f};
  md.ccm = {1, 0, 0, 0, 1, 0, 0, 0, 1};
  md.black_level = 256;
  md.datetime = "2026:12:03 21:00:00";
  return md;
}

int check(const std::string& args) {
  const std::string cmd = std::string("python3 -I ") + PT_CHECK_DNG_SCRIPT + " " + args;
  return std::system(cmd.c_str());
}

}  // namespace

TEST(DngColorMatrix, IdentityCcmGivesXyzToSrgb) {
  auto m = pt::dng_color_matrix({1, 0, 0, 0, 1, 0, 0, 0, 1}, {1.0f, 1.0f});
  const float want[9] = {3.2404542f, -1.5371385f, -0.4985314f, -0.9692660f, 1.8760108f,
                         0.0415560f, 0.0556434f, -0.2040259f, 1.0572252f};
  for (int i = 0; i < 9; ++i) EXPECT_NEAR(m[i], want[i], 1e-3) << i;
}

TEST(DngColorMatrix, GainsScaleRows) {
  auto m = pt::dng_color_matrix({1, 0, 0, 0, 1, 0, 0, 0, 1}, {2.0f, 4.0f});
  EXPECT_NEAR(m[0], 3.2404542f / 2, 1e-3);
  EXPECT_NEAR(m[4], 1.8760108f, 1e-3);
  EXPECT_NEAR(m[8], 1.0572252f / 4, 1e-3);
}

TEST(DngWriter, WritesReadableFileAtomically) {
  const fs::path dir = temp_dir();
  const uint32_t w = 64, h = 48;
  std::vector<uint16_t> px(w * h);
  for (uint32_t y = 0; y < h; ++y)
    for (uint32_t x = 0; x < w; ++x) px[y * w + x] = static_cast<uint16_t>(256 + x * 50 + y);
  pt::RawImage img{w, h, w * 2, pt::BayerOrder::RGGB, 12, false,
                   reinterpret_cast<const uint8_t*>(px.data())};
  const fs::path out = dir / "PT_00001.DNG";
  pt::write_dng(out.string(), img, base_md());

  EXPECT_TRUE(fs::exists(out));
  EXPECT_FALSE(fs::exists(out.string() + ".tmp"));
  EXPECT_EQ(check(out.string() +
                  " --width 64 --height 48 --cfa RGGB --black 256 --baseline-exposure 1.0"
                  " --exposure-time 0.008 --iso 800 --pixel 0,0,256 --pixel 10,3,759"
                  " --bits 12 --max-bytes 9000"),  // 64*48*1.5 = 4608 bytes of pixels + tags
            0);
}

TEST(DngWriter, UnpacksCsi2Packed12Bit) {
  // LibRaw rejects images under ~22 px, so use 32x24. Stride 64 bytes (48 used).
  const fs::path dir = temp_dir();
  const uint32_t w = 32, h = 24, stride = 64;
  auto value = [](uint32_t x, uint32_t y) -> uint16_t {
    if (x == 5 && y == 2) return 0xFFF;
    return static_cast<uint16_t>((x * 97 + y * 31) % 4096);
  };
  std::vector<uint8_t> buf(stride * h, 0);
  for (uint32_t y = 0; y < h; ++y)
    for (uint32_t x = 0; x < w; x += 2) {
      const uint16_t a = value(x, y), b = value(x + 1, y);
      uint8_t* d = &buf[y * stride + (x / 2) * 3];
      d[0] = static_cast<uint8_t>(a >> 4);
      d[1] = static_cast<uint8_t>(b >> 4);
      d[2] = static_cast<uint8_t>(((b & 0xF) << 4) | (a & 0xF));
    }
  pt::RawImage img{w, h, stride, pt::BayerOrder::BGGR, 12, true, buf.data()};
  const fs::path out = dir / "PT_00002.DNG";
  pt::write_dng(out.string(), img, base_md());
  EXPECT_EQ(check(out.string() +
                  " --width 32 --height 24 --cfa BGGR --pixel 0,0,0 --pixel 3,0,291"
                  " --pixel 1,1,128 --pixel 2,1,225 --pixel 5,2,4095 --pixel 31,23,3720 --bits 12"),
            0);
}

TEST(DngWriter, FailureLeavesNoTempFile) {
  const fs::path dir = temp_dir();
  const fs::path out = dir / "missing_subdir" / "PT_00003.DNG";
  std::vector<uint16_t> px(4 * 2, 300);
  pt::RawImage img{4, 2, 8, pt::BayerOrder::RGGB, 12, false,
                   reinterpret_cast<const uint8_t*>(px.data())};
  EXPECT_THROW(pt::write_dng(out.string(), img, base_md()), std::runtime_error);
  EXPECT_FALSE(fs::exists(out.string() + ".tmp"));
  EXPECT_FALSE(fs::exists(out));
}
