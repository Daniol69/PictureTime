#include "shot_log.h"

#include <cinttypes>
#include <cstdio>

namespace pt {

std::string csv_header() {
  return "index,press_ns,sensor_ns,latency_ms,exposure_us,analogue_gain,digital_gain,write_ms";
}

std::string to_csv_line(const ShotRecord& r) {
  const int64_t start_ns = static_cast<int64_t>(r.sensor_ts_ns) - static_cast<int64_t>(r.exposure_us) * 1000;
  const double latency_ms = static_cast<double>(start_ns - static_cast<int64_t>(r.press_ts_ns)) / 1e6;
  char buf[192];
  std::snprintf(buf, sizeof buf, "%d,%" PRIu64 ",%" PRIu64 ",%.1f,%" PRIu32 ",%.2f,%.2f,%" PRIu32,
                r.index, r.press_ts_ns, r.sensor_ts_ns, latency_ms, r.exposure_us,
                r.analogue_gain, r.digital_gain, r.write_ms);
  return buf;
}

std::string boot_line(double app_start_s, double ready_s) {
  char buf[64];
  std::snprintf(buf, sizeof buf, "app_start_s=%.3f ready_s=%.3f", app_start_s, ready_s);
  return buf;
}

}  // namespace pt
