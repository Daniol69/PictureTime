#pragma once
#include <cstdint>
#include <deque>
#include <optional>

namespace pt {

// Shutter presses waiting to be served, oldest first. A press within
// kMergeNs of the previous one is treated as the same press.
class PressQueue {
 public:
  static constexpr uint64_t kMergeNs = 30'000'000;  // 30 ms

  void add(uint64_t ts_ns);
  std::optional<uint64_t> pop();
  bool empty() const { return presses_.empty(); }

 private:
  std::deque<uint64_t> presses_;
  std::optional<uint64_t> last_added_;
};

}  // namespace pt
