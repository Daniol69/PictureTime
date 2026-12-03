#pragma once
#include <chrono>
#include <cstdint>
#include <optional>
#include <string_view>

namespace pt {

constexpr float kMaxAnalogueGain = 22.26f;  // IMX477

// "1/125" -> 8000 us, "1" -> 1000000 us. Only the dial values are accepted.
std::optional<int> parse_shutter(std::string_view text);

struct GainSplit {
  float analogue;
  float digital;
};
// ISO 100 = total gain 1.0; analogue capped at kMaxAnalogueGain.
GainSplit iso_to_gain(int iso);

// max(1000 ms, 3 x exposure + 200 ms)
std::chrono::milliseconds frame_wait_timeout(uint32_t exposure_us);

struct FrameInfo {
  uint64_t sensor_ts_ns;  // libcamera SensorTimestamp
  uint32_t exposure_us;
  uint64_t sequence;
};
// True if the exposure began at or after the press:
// sensor_ts_ns - exposure_us*1000 >= press_ts_ns.
bool exposure_started_after(const FrameInfo& frame, uint64_t press_ts_ns);

}  // namespace pt
