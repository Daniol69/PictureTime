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

// One shot in "switch" capture mode: how long the sensor took to go to full resolution and back.
struct SwitchRecord {
  int index;
  double to_full_ms;   // press handled -> camera restarted in full resolution
  double frame_ms;     // press handled -> first full-resolution frame after the press received
  double back_ms;      // shot received -> first preview frame in the fast mode again
  double preview_fps;  // preview frame rate just before the press
  uint32_t preview_exposure_us;
  float preview_gain;
  uint32_t shot_exposure_us;
  float shot_gain;
};

std::string switch_csv_header();
std::string to_switch_csv_line(const SwitchRecord& record);

}  // namespace pt
