#include <gtest/gtest.h>
#include "preview_layout.h"

TEST(PreviewLayout, FourThreeOnSixteenNineIsPillarboxed) {
  const pt::Rect r = pt::fit_rect(640, 480, 1920, 1080);
  EXPECT_EQ(r.w, 1440);
  EXPECT_EQ(r.h, 1080);
  EXPECT_EQ(r.x, 240);
  EXPECT_EQ(r.y, 0);
}

TEST(PreviewLayout, SameAspectFillsTheScreen) {
  const pt::Rect r = pt::fit_rect(640, 480, 1024, 768);
  EXPECT_EQ(r.x, 0);
  EXPECT_EQ(r.y, 0);
  EXPECT_EQ(r.w, 1024);
  EXPECT_EQ(r.h, 768);
}

TEST(PreviewLayout, TallScreenIsLetterboxed) {
  const pt::Rect r = pt::fit_rect(640, 480, 720, 1280);
  EXPECT_EQ(r.w, 720);
  EXPECT_EQ(r.h, 540);
  EXPECT_EQ(r.x, 0);
  EXPECT_EQ(r.y, 370);
}

TEST(PreviewLayout, SizesAndOffsetsAreEven) {
  const pt::Rect r = pt::fit_rect(640, 480, 1366, 768);
  EXPECT_EQ(r.w % 2, 0);
  EXPECT_EQ(r.h % 2, 0);
  EXPECT_EQ(r.x % 2, 0);
  EXPECT_EQ(r.y % 2, 0);
  EXPECT_LE(r.x + r.w, 1366);
  EXPECT_LE(r.y + r.h, 768);
}

TEST(PreviewLayout, DegenerateInputGivesEmptyRect) {
  const pt::Rect r = pt::fit_rect(0, 480, 1920, 1080);
  EXPECT_EQ(r.w, 0);
  EXPECT_EQ(r.h, 0);
}
