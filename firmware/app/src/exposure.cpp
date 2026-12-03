#include "exposure.h"

#include <algorithm>
#include <string>

namespace pt {

std::optional<int> parse_shutter(std::string_view text) {
  static constexpr struct { std::string_view label; int us; } kDial[] = {
      {"1/1000", 1000},  {"1/500", 2000},    {"1/250", 4000},    {"1/125", 8000},
      {"1/60", 16667},   {"1/30", 33333},    {"1/15", 66667},    {"1/8", 125000},
      {"1/4", 250000},   {"1/2", 500000},    {"1", 1000000},
  };
  for (const auto& d : kDial) {
    if (d.label == text) return d.us;
  }
  return std::nullopt;
}

GainSplit iso_to_gain(int iso) {
  const float total = static_cast<float>(iso) / 100.0f;
  const float analogue = std::min(total, kMaxAnalogueGain);
  return {analogue, total / analogue};
}

std::chrono::milliseconds frame_wait_timeout(uint32_t exposure_us) {
  const int64_t scaled = 3 * static_cast<int64_t>(exposure_us) / 1000 + 200;
  return std::chrono::milliseconds(std::max<int64_t>(1000, scaled));
}

bool exposure_started_after(const FrameInfo& frame, uint64_t press_ts_ns) {
  const int64_t start = static_cast<int64_t>(frame.sensor_ts_ns) -
                        static_cast<int64_t>(frame.exposure_us) * 1000;
  return start >= static_cast<int64_t>(press_ts_ns);
}

}  // namespace pt
