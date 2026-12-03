#pragma once
#include <cstdint>
#include <string>

namespace pt {

struct ShotRecord {
  int index;
  uint64_t press_ts_ns;
  uint64_t sensor_ts_ns;
  uint32_t exposure_us;
  float analogue_gain;
  float digital_gain;
  uint32_t write_ms;
};

std::string csv_header();
std::string to_csv_line(const ShotRecord& record);
std::string boot_line(double app_start_s, double ready_s);

}  // namespace pt
