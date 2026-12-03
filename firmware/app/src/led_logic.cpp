#include "led_logic.h"

namespace pt {

void LedLogic::set(LedState state, Clock::time_point now) {
  if (state == LedState::Error) {
    error_until_ = now + kErrorDuration;
    return;
  }
  base_ = state;
}

LedState LedLogic::effective(Clock::time_point now) const {
  return now < error_until_ ? LedState::Error : base_;
}

}  // namespace pt
