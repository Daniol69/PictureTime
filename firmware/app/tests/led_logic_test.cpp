#include <gtest/gtest.h>
#include "led_logic.h"

using namespace std::chrono_literals;
using pt::LedState;

TEST(LedLogic, ErrorSurvivesReadyRequestUntilItExpires) {
  pt::LedLogic led;
  const auto t0 = pt::LedLogic::Clock::time_point{} + 100s;
  led.set(LedState::Ready, t0);
  led.set(LedState::Error, t0);
  led.set(LedState::Ready, t0 + 1ms);  // main loop asks for Ready right away
  EXPECT_EQ(led.effective(t0 + 1ms), LedState::Error);
  EXPECT_EQ(led.effective(t0 + 1999ms), LedState::Error);
  EXPECT_EQ(led.effective(t0 + 2000ms), LedState::Ready);
}

TEST(LedLogic, StateRequestedDuringErrorIsShownAfterIt) {
  pt::LedLogic led;
  const auto t0 = pt::LedLogic::Clock::time_point{} + 100s;
  led.set(LedState::Error, t0);
  led.set(LedState::Writing, t0 + 500ms);
  EXPECT_EQ(led.effective(t0 + 2500ms), LedState::Writing);
}

TEST(LedLogic, PlainTransitions) {
  pt::LedLogic led;
  const auto t0 = pt::LedLogic::Clock::time_point{} + 100s;
  EXPECT_EQ(led.effective(t0), LedState::Off);
  led.set(LedState::Writing, t0);
  EXPECT_EQ(led.effective(t0), LedState::Writing);
  led.set(LedState::Ready, t0);
  EXPECT_EQ(led.effective(t0), LedState::Ready);
}
