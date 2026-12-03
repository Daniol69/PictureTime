#include "hw/gpio.h"

#include <gpiod.h>

#include <fcntl.h>
#include <unistd.h>

#include <cerrno>
#include <stdexcept>
#include <string>

namespace pt {
namespace {

gpiod_line_request* request_line(gpiod_chip* chip, unsigned line, bool output) {
  gpiod_line_settings* s = gpiod_line_settings_new();
  gpiod_line_config* lc = gpiod_line_config_new();
  gpiod_request_config* rc = gpiod_request_config_new();
  if (!s || !lc || !rc) throw std::runtime_error("gpiod: out of memory");
  if (output) {
    gpiod_line_settings_set_direction(s, GPIOD_LINE_DIRECTION_OUTPUT);
    gpiod_line_settings_set_output_value(s, GPIOD_LINE_VALUE_INACTIVE);
  } else {
    gpiod_line_settings_set_direction(s, GPIOD_LINE_DIRECTION_INPUT);
    gpiod_line_settings_set_bias(s, GPIOD_LINE_BIAS_PULL_UP);
    gpiod_line_settings_set_edge_detection(s, GPIOD_LINE_EDGE_FALLING);
    gpiod_line_settings_set_debounce_period_us(s, 5000);
    gpiod_line_settings_set_event_clock(s, GPIOD_LINE_CLOCK_MONOTONIC);
  }
  gpiod_line_config_add_line_settings(lc, &line, 1, s);
  gpiod_request_config_set_consumer(rc, "picturetime");
  gpiod_line_request* req = gpiod_chip_request_lines(chip, rc, lc);
  gpiod_request_config_free(rc);
  gpiod_line_config_free(lc);
  gpiod_line_settings_free(s);
  if (!req) throw std::runtime_error("gpiod: cannot request line " + std::to_string(line));
  return req;
}

gpiod_chip* open_chip(const char* path) {
  gpiod_chip* chip = gpiod_chip_open(path);
  if (!chip) throw std::runtime_error(std::string("gpiod: cannot open ") + path);
  return chip;
}

}  // namespace

ShutterButton::ShutterButton(const char* chip, unsigned line) : chip_(open_chip(chip)) {
  req_ = request_line(chip_, line, false);
  events_ = gpiod_edge_event_buffer_new(8);
  if (!events_) throw std::runtime_error("gpiod: out of memory");
}

ShutterButton::~ShutterButton() {
  if (events_) gpiod_edge_event_buffer_free(events_);
  if (req_) gpiod_line_request_release(req_);
  if (chip_) gpiod_chip_close(chip_);
}

void ShutterButton::read_events() {
  const int n = gpiod_line_request_read_edge_events(req_, events_, 8);
  for (int i = 0; i < n; ++i)
    pending_.add(gpiod_edge_event_get_timestamp_ns(gpiod_edge_event_buffer_get_event(events_, i)));
}

std::optional<uint64_t> ShutterButton::wait_press(std::chrono::milliseconds timeout) {
  // Drain whatever arrived while the caller was busy, without blocking.
  while (gpiod_line_request_wait_edge_events(req_, 0) > 0) read_events();
  if (auto ts = pending_.pop()) return ts;

  const int64_t ns = std::chrono::duration_cast<std::chrono::nanoseconds>(timeout).count();
  const int ready = gpiod_line_request_wait_edge_events(req_, ns);
  if (ready < 0) {
    if (errno == EINTR) return std::nullopt;  // a signal (e.g. SIGTERM): let the caller check it
    throw std::runtime_error("gpiod: wait failed");
  }
  if (ready > 0) read_events();
  return pending_.pop();
}

StatusLed::StatusLed(const char* chip, unsigned line) : chip_(open_chip(chip)), line_(line) {
  req_ = request_line(chip_, line, true);
  // Also drive the board's own green LED, so a status light works with nothing soldered.
  for (const char* name : {"ACT", "led0"}) {
    const std::string dir = std::string("/sys/class/leds/") + name;
    const int trig = ::open((dir + "/trigger").c_str(), O_WRONLY);
    if (trig < 0) continue;
    ssize_t ignored = ::write(trig, "none", 4);
    (void)ignored;
    ::close(trig);
    board_led_fd_ = ::open((dir + "/brightness").c_str(), O_WRONLY);
    if (board_led_fd_ >= 0) break;
  }
  blinker_ = std::thread([this] { run(); });
}

StatusLed::~StatusLed() {
  stop_ = true;
  blinker_.join();
  write(false);
  if (board_led_fd_ >= 0) ::close(board_led_fd_);
  gpiod_line_request_release(req_);
  gpiod_chip_close(chip_);
}

void StatusLed::set(LedState state) {
  std::lock_guard<std::mutex> lock(mu_);
  logic_.set(state, std::chrono::steady_clock::now());
}

void StatusLed::write(bool on) {
  gpiod_line_request_set_value(req_, line_, on ? GPIOD_LINE_VALUE_ACTIVE : GPIOD_LINE_VALUE_INACTIVE);
  if (board_led_fd_ >= 0) {
    ::lseek(board_led_fd_, 0, SEEK_SET);
    ssize_t ignored = ::write(board_led_fd_, on ? "1" : "0", 1);
    (void)ignored;
  }
}

void StatusLed::run() {
  using namespace std::chrono;
  while (!stop_) {
    LedState s;
    {
      std::lock_guard<std::mutex> lock(mu_);
      s = logic_.effective(steady_clock::now());
    }
    const auto now_ms = duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count();
    switch (s) {
      case LedState::Off: write(false); break;
      case LedState::Ready: write(true); break;
      case LedState::Writing: write((now_ms / 125) % 2 == 0); break;  // 4 Hz
      case LedState::Error: write((now_ms / 50) % 2 == 0); break;     // 10 Hz
    }
    std::this_thread::sleep_for(milliseconds(25));
  }
}

}  // namespace pt
