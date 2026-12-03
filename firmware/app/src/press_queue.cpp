#include "press_queue.h"

namespace pt {

void PressQueue::add(uint64_t ts_ns) {
  const bool same_press = last_added_ && ts_ns >= *last_added_ && ts_ns - *last_added_ < kMergeNs;
  last_added_ = ts_ns;
  if (!same_press) presses_.push_back(ts_ns);
}

std::optional<uint64_t> PressQueue::pop() {
  if (presses_.empty()) return std::nullopt;
  const uint64_t ts = presses_.front();
  presses_.pop_front();
  return ts;
}

}  // namespace pt
