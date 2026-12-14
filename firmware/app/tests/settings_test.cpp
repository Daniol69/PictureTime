#include <gtest/gtest.h>
#include "settings.h"

TEST(Settings, EmptyTextGivesDefaults) {
  auto r = pt::parse_settings("");
  EXPECT_FALSE(r.settings.shutter_us);
  EXPECT_FALSE(r.settings.iso);
  EXPECT_EQ(r.settings.mode, pt::ColorMode::Color);
  EXPECT_TRUE(r.settings.bw_push);
  EXPECT_TRUE(r.warnings.empty());
}

TEST(Settings, ParsesAllKeys) {
  auto r = pt::parse_settings("# c\nshutter = 1/125\niso=1600\nmode=bw\nbw_push=off\n");
  ASSERT_TRUE(r.settings.shutter_us);
  EXPECT_EQ(*r.settings.shutter_us, 8000);
  ASSERT_TRUE(r.settings.iso);
  EXPECT_EQ(*r.settings.iso, 1600);
  EXPECT_EQ(r.settings.mode, pt::ColorMode::BW);
  EXPECT_FALSE(r.settings.bw_push);
  EXPECT_TRUE(r.warnings.empty());
}

TEST(Settings, AutoValuesAreNullopt) {
  auto r = pt::parse_settings("shutter=auto\niso=AUTO\nmode=color\nbw_push=on\n");
  EXPECT_FALSE(r.settings.shutter_us);
  EXPECT_FALSE(r.settings.iso);
  EXPECT_EQ(r.settings.mode, pt::ColorMode::Color);
  EXPECT_TRUE(r.settings.bw_push);
  EXPECT_TRUE(r.warnings.empty());
}

TEST(Settings, InvalidValueWarnsAndKeepsDefault) {
  auto r = pt::parse_settings("iso=250\nfoo=bar\n");
  EXPECT_FALSE(r.settings.iso);
  EXPECT_EQ(r.warnings.size(), 2u);
}

TEST(Settings, WindowsLineEndingsAndMissingEquals) {
  auto r = pt::parse_settings("iso=400\r\njunkline\r\n");
  ASSERT_TRUE(r.settings.iso);
  EXPECT_EQ(*r.settings.iso, 400);
  EXPECT_EQ(r.warnings.size(), 1u);
}

TEST(Settings, PreviewDefaultsToAutoAndCanBeTurnedOff) {
  EXPECT_TRUE(pt::parse_settings("").settings.preview);
  auto off = pt::parse_settings("preview = off\n");
  EXPECT_FALSE(off.settings.preview);
  EXPECT_TRUE(off.warnings.empty());
  EXPECT_TRUE(pt::parse_settings("preview=auto\n").settings.preview);
  auto bad = pt::parse_settings("preview=maybe\n");
  EXPECT_TRUE(bad.settings.preview);
  EXPECT_EQ(bad.warnings.size(), 1u);
}

TEST(Settings, CaptureModeDefaultsToContinuousAndAcceptsSwitch) {
  EXPECT_EQ(pt::parse_settings("").settings.capture, pt::CaptureMode::Continuous);
  auto sw = pt::parse_settings("capture = switch\n");
  EXPECT_EQ(sw.settings.capture, pt::CaptureMode::Switch);
  EXPECT_TRUE(sw.warnings.empty());
  EXPECT_EQ(pt::parse_settings("capture=continuous\n").settings.capture, pt::CaptureMode::Continuous);
  auto bad = pt::parse_settings("capture=fast\n");
  EXPECT_EQ(bad.settings.capture, pt::CaptureMode::Continuous);
  EXPECT_EQ(bad.warnings.size(), 1u);
}
