#pragma once
#include <chrono>

namespace pt {

enum class LedState { Off, Ready, Writing, Error };

// Decides what the status LED shows. An Error lasts kErrorDuration even if
// another state is requested meanwhile; that state is shown once the error ends.
class LedLogic {
 public:
  using Clock = std::chrono::steady_clock;
  static constexpr std::chrono::milliseconds kErrorDuration{2000};

  void set(LedState state, Clock::time_point now);
  LedState effective(Clock::time_point now) const;

 private:
  LedState base_ = LedState::Off;
  Clock::time_point error_until_{};
};

}  // namespace pt
