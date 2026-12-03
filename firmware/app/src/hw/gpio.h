#pragma once
#include <atomic>
#include <chrono>
#include <cstdint>
#include <mutex>
#include <optional>
#include <thread>

struct gpiod_chip;
struct gpiod_line_request;
struct gpiod_edge_event_buffer;

namespace pt {

// Falling-edge button on a pull-up input (libgpiod v2). Event timestamps use CLOCK_MONOTONIC.
class ShutterButton {
 public:
  ShutterButton(const char* chip, unsigned line);
  ~ShutterButton();
  ShutterButton(const ShutterButton&) = delete;
  ShutterButton& operator=(const ShutterButton&) = delete;

  // Returns the press timestamp in ns, or nullopt on timeout.
  std::optional<uint64_t> wait_press(std::chrono::milliseconds timeout);

 private:
  gpiod_chip* chip_ = nullptr;
  gpiod_line_request* req_ = nullptr;
  gpiod_edge_event_buffer* events_ = nullptr;
};

enum class LedState { Off, Ready, Writing, Error };

// Ready = steady on, Writing = 4 Hz blink, Error = 10 Hz blink for 2 s then back to the previous state.
class StatusLed {
 public:
  StatusLed(const char* chip, unsigned line);
  ~StatusLed();
  StatusLed(const StatusLed&) = delete;
  StatusLed& operator=(const StatusLed&) = delete;

  void set(LedState state);

 private:
  void run();
  void write(bool on);

  gpiod_chip* chip_ = nullptr;
  gpiod_line_request* req_ = nullptr;
  unsigned line_;
  std::mutex mu_;
  LedState state_ = LedState::Off;
  LedState before_error_ = LedState::Off;
  std::chrono::steady_clock::time_point error_until_{};
  std::atomic<bool> stop_{false};
  std::thread blinker_;
};

}  // namespace pt
