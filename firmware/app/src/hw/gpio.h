#pragma once
#include <atomic>
#include <chrono>
#include <cstdint>
#include <mutex>
#include <optional>
#include <thread>

#include "led_logic.h"
#include "press_queue.h"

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

  // Returns the oldest unserved press timestamp in ns, or nullopt on timeout or signal.
  // Presses made while the caller was busy are queued, not dropped.
  std::optional<uint64_t> wait_press(std::chrono::milliseconds timeout);

 private:
  void read_events();

  PressQueue pending_;
  gpiod_chip* chip_ = nullptr;
  gpiod_line_request* req_ = nullptr;
  gpiod_edge_event_buffer* events_ = nullptr;
};

// Ready = steady on, Writing = 4 Hz blink, Error = 10 Hz blink for 2 s (see LedLogic).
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
  int board_led_fd_ = -1;  // the Pi's own green LED (sysfs), mirrors the status LED
  std::mutex mu_;
  LedLogic logic_;
  std::atomic<bool> stop_{false};
  std::thread blinker_;
};

}  // namespace pt
