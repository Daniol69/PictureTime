#include <gtest/gtest.h>
#include "exposure.h"

TEST(Exposure, ShutterValues) {
  EXPECT_EQ(*pt::parse_shutter("1/1000"), 1000);
  EXPECT_EQ(*pt::parse_shutter("1/125"), 8000);
  EXPECT_EQ(*pt::parse_shutter("1/4"), 250000);
  EXPECT_EQ(*pt::parse_shutter("1/2"), 500000);
  EXPECT_EQ(*pt::parse_shutter("1"), 1000000);
  EXPECT_FALSE(pt::parse_shutter("1/100"));
  EXPECT_FALSE(pt::parse_shutter(""));
}

TEST(Exposure, IsoSplitsGain) {
  auto g100 = pt::iso_to_gain(100);
  EXPECT_FLOAT_EQ(g100.analogue, 1.0f);
  EXPECT_FLOAT_EQ(g100.digital, 1.0f);
  auto g1600 = pt::iso_to_gain(1600);
  EXPECT_FLOAT_EQ(g1600.analogue, 16.0f);
  EXPECT_FLOAT_EQ(g1600.digital, 1.0f);
  auto g6400 = pt::iso_to_gain(6400);
  EXPECT_FLOAT_EQ(g6400.analogue, 22.26f);
  EXPECT_NEAR(g6400.digital, 64.0f / 22.26f, 1e-4);
}

TEST(Exposure, WaitTimeoutCoversLongExposures) {
  EXPECT_EQ(pt::frame_wait_timeout(8000).count(), 1000);
  EXPECT_EQ(pt::frame_wait_timeout(250000).count(), 1000);
  EXPECT_EQ(pt::frame_wait_timeout(1000000).count(), 3200);
}

TEST(Exposure, StartedAfterPress) {
  pt::FrameInfo f{1'000'000'000, 10'000, 1};
  EXPECT_TRUE(pt::exposure_started_after(f, 990'000'000));
  EXPECT_FALSE(pt::exposure_started_after(f, 990'000'001));
}
