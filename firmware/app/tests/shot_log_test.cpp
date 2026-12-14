#include <gtest/gtest.h>
#include "shot_log.h"

TEST(ShotLog, CsvHeader) {
  EXPECT_EQ(pt::csv_header(),
            "index,press_ns,sensor_ns,latency_ms,exposure_us,analogue_gain,digital_gain,write_ms");
}

TEST(ShotLog, CsvLine) {
  pt::ShotRecord r{5, 1'000'000'000, 1'060'000'000, 10'000, 4.0f, 1.0f, 820};
  EXPECT_EQ(pt::to_csv_line(r), "5,1000000000,1060000000,50.0,10000,4.00,1.00,820");
}

TEST(ShotLog, CsvLineNegativeLatencyIsVisible) {
  // A frame whose exposure began before the press must show up as negative, not wrap.
  pt::ShotRecord r{1, 1'000'000'000, 1'005'000'000, 10'000, 1.0f, 1.0f, 0};
  EXPECT_EQ(pt::to_csv_line(r), "1,1000000000,1005000000,-5.0,10000,1.00,1.00,0");
}

TEST(ShotLog, BootLine) {
  EXPECT_EQ(pt::boot_line(1.2341, 2.5), "app_start_s=1.234 ready_s=2.500");
}

TEST(ShotLog, SwitchRecordLine) {
  pt::SwitchRecord r{7, 412.34, 530.0, 380.25, 39.7, 33000, 4.5f, 32950, 4.47f};
  EXPECT_EQ(pt::switch_csv_header(),
            "index,to_full_ms,frame_ms,back_ms,preview_fps,preview_exposure_us,preview_gain,shot_exposure_us,shot_gain");
  EXPECT_EQ(pt::to_switch_csv_line(r), "7,412.3,530.0,380.2,39.7,33000,4.50,32950,4.47");
}
