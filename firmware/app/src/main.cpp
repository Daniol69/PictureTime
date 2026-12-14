// picturetime: camera application for the Raspberry Pi Zero 2 W + HQ camera.
#include <fcntl.h>
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <unistd.h>

#include <atomic>
#include <chrono>
#include <csignal>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

#include "dng_writer.h"
#include "exposure.h"
#include "hw/capture.h"
#include "hw/drm_preview.h"
#include "hw/gpio.h"
#include "settings.h"
#include "shot_log.h"
#include "storage.h"
#include "writer_queue.h"

namespace fs = std::filesystem;
using namespace std::chrono;

namespace {

const char* kDataDir = "/data";
const char* kGpioChip = "/dev/gpiochip0";
constexpr unsigned kShutterLine = 17;
constexpr unsigned kLedLine = 27;
constexpr size_t kQueueCapacity = 3;
const char* kRemoteTrigger = "/run/picturetime.shoot";

std::atomic<bool> g_stop{false};
void on_signal(int) { g_stop = true; }

double boottime_s() {
  timespec ts{};
  clock_gettime(CLOCK_BOOTTIME, &ts);
  return ts.tv_sec + ts.tv_nsec / 1e9;
}

std::string read_file(const fs::path& p) {
  std::ifstream in(p);
  std::stringstream ss;
  ss << in.rdbuf();
  return ss.str();
}

// Flushes the whole /data filesystem. Besides the data, this clears the exFAT
// "volume dirty" flag, so a power cut does not leave the card flagged for repair.
int g_data_fd = -1;
void sync_data() {
  if (g_data_fd >= 0) ::syncfs(g_data_fd);
}

// Appends one line and fsyncs, so the log survives a power cut.
void append_line(const fs::path& p, const std::string& line, const std::string& header = "") {
  const bool fresh = !fs::exists(p);
  const int fd = ::open(p.c_str(), O_WRONLY | O_CREAT | O_APPEND, 0644);
  if (fd < 0) return;
  std::string text = (fresh && !header.empty() ? header + "\n" : "") + line + "\n";
  ssize_t ignored = ::write(fd, text.data(), text.size());
  (void)ignored;
  ::fsync(fd);
  ::close(fd);
  sync_data();
}

std::vector<std::string> list_names(const fs::path& dir) {
  std::vector<std::string> names;
  std::error_code ec;
  for (const auto& e : fs::directory_iterator(dir, ec)) names.push_back(e.path().filename().string());
  return names;
}

bool data_mount_ok(const fs::path& data) {
  struct stat d {}, r {};
  struct statvfs v {};
  if (stat(data.c_str(), &d) != 0 || stat("/", &r) != 0 || statvfs(data.c_str(), &v) != 0) return false;
  return pt::usable_data_mount(d.st_dev, r.st_dev, (v.f_flag & ST_RDONLY) != 0);
}

uint64_t free_bytes(const fs::path& dir) {
  struct statvfs s {};
  if (statvfs(dir.c_str(), &s) != 0) return 0;
  return static_cast<uint64_t>(s.f_bavail) * s.f_frsize;
}

void log_temperature() {
  std::ifstream in("/sys/class/thermal/thermal_zone0/temp");
  long milli = 0;
  if (in >> milli) std::cerr << "temp_c=" << milli / 1000.0 << '\n';
}

}  // namespace

int main() {
  const double app_start = boottime_s();
  std::signal(SIGTERM, on_signal);
  std::signal(SIGINT, on_signal);

  const fs::path data(kDataDir);
  const fs::path dcim = data / "DCIM";
  pt::Settings settings;
  if (fs::exists(data / "picturetime.conf")) {
    auto parsed = pt::parse_settings(read_file(data / "picturetime.conf"));
    for (const auto& w : parsed.warnings) std::cerr << "picturetime.conf: " << w << '\n';
    settings = parsed.settings;
  }

  try {
    pt::StatusLed led(kGpioChip, kLedLine);
    if (!data_mount_ok(data)) {
      // Without the PHOTOS partition every shot would be lost: refuse to run, blink Error.
      std::cerr << "fatal: /data is not a writable PHOTOS partition\n";
      while (!g_stop) {
        led.set(pt::LedState::Error);
        std::this_thread::sleep_for(milliseconds(500));
      }
      return 1;
    }
    g_data_fd = ::open(data.c_str(), O_RDONLY | O_DIRECTORY);
    std::error_code ec;
    fs::create_directories(dcim, ec);
    for (const auto& name : pt::stale_temp_files(list_names(dcim))) fs::remove(dcim / name, ec);

    pt::ShutterButton button(kGpioChip, kShutterLine);
    // Declared before the camera so that it outlives it: the camera's last frames may still be on screen.
    std::unique_ptr<pt::DrmPreview> preview;
    if (settings.preview) {
      std::string why;
      preview = pt::DrmPreview::open(why);
      if (preview)
        std::cerr << "preview: " << preview->screen_width() << 'x' << preview->screen_height() << " on "
                  << preview->device() << '\n';
      else
        std::cerr << "preview: off (" << why << ")\n";
    }
    const bool switching = settings.capture == pt::CaptureMode::Switch;
    if (switching) std::cerr << "capture: switch (test) - fast preview, full resolution only for the shot\n";
    pt::CaptureSession camera(settings, switching ? pt::SensorMode::Fast : pt::SensorMode::Full);
    camera.set_preview(preview.get());
    camera.start();
    if (!camera.wait_completed(3, seconds(5)))  // let auto-exposure settle
      throw std::runtime_error("camera delivers no frames");

    led.set(pt::LedState::Ready);
    const double ready = boottime_s();
    append_line(data / "boot.log", pt::boot_line(app_start, ready));
    { std::ofstream flag("/run/picturetime.ready"); }  // lets the workshop image start Wi-Fi/SSH after us
    std::cerr << pt::boot_line(app_start, ready) << '\n';

    int next_index = pt::next_photo_index(list_names(dcim));
    pt::WriterQueue queue(kQueueCapacity);
    auto last_temp = steady_clock::now() - minutes(1);
    size_t seen_failures = 0;

    while (!g_stop) {
      if (steady_clock::now() - last_temp >= minutes(1)) {
        log_temperature();
        sync_data();  // also flushes picturetime.log (stderr is redirected there)
        last_temp = steady_clock::now();
      }
      if (const size_t f = queue.failures(); f != seen_failures) {
        seen_failures = f;
        led.set(pt::LedState::Error);  // a photo could not be written
      }
      if (queue.pending() == 0) led.set(pt::LedState::Ready);

      auto press = button.wait_press(milliseconds(200));
      if (!press && fs::remove(kRemoteTrigger, ec)) {
        // Remote shot (workshop image, over SSH): `touch /run/picturetime.shoot`.
        timespec ts{};
        clock_gettime(CLOCK_MONOTONIC, &ts);
        press = static_cast<uint64_t>(ts.tv_sec) * 1'000'000'000ull + static_cast<uint64_t>(ts.tv_nsec);
      }
      if (!press) continue;

      if (!pt::enough_space(free_bytes(data), queue.pending())) {
        std::cerr << "card full: shot skipped\n";
        led.set(pt::LedState::Error);
        continue;
      }
      const uint32_t expected_exposure = settings.shutter_us ? *settings.shutter_us : 100000;
      std::optional<pt::SwitchRecord> sw;
      if (switching) {
        // Test mode: measure how long the sensor takes to go to full resolution and back.
        sw = pt::SwitchRecord{};
        sw->preview_fps = camera.recent_fps();
        sw->preview_exposure_us = camera.last_exposure_us();
        sw->preview_gain = camera.last_gain();
        const auto t0 = steady_clock::now();
        camera.switch_mode(pt::SensorMode::Full);
        sw->to_full_ms = duration<double, std::milli>(steady_clock::now() - t0).count();
      }
      const auto t_wait = steady_clock::now();
      auto frame = camera.wait_frame_after(*press, pt::frame_wait_timeout(expected_exposure) + (switching ? seconds(2) : seconds(0)));
      if (sw) {
        sw->frame_ms = sw->to_full_ms + duration<double, std::milli>(steady_clock::now() - t_wait).count();
        const auto t1 = steady_clock::now();
        const int before = camera.completed();
        camera.switch_mode(pt::SensorMode::Fast);
        camera.wait_completed(before + 1, seconds(2));
        sw->back_ms = duration<double, std::milli>(steady_clock::now() - t1).count();
      }
      if (!frame) {
        std::cerr << "no frame after press (timeout)\n";
        led.set(pt::LedState::Error);
        continue;
      }
      const int index = next_index++;
      if (sw) {
        sw->index = index;
        sw->shot_exposure_us = frame->info.exposure_us;
        sw->shot_gain = frame->md.analogue_gain;
        append_line(data / "switch.csv", pt::to_switch_csv_line(*sw), pt::switch_csv_header());
      }
      const uint64_t press_ns = *press;
      led.set(pt::LedState::Writing);
      queue.push([frame = std::move(*frame), index, press_ns, dcim, data]() mutable {
        frame.image.data = frame.pixels.data();  // re-point after the move
        const auto t0 = steady_clock::now();
        pt::write_dng((dcim / pt::photo_filename(index)).string(), frame.image, frame.md);
        const auto write_ms = duration_cast<milliseconds>(steady_clock::now() - t0).count();
        pt::ShotRecord rec{index, press_ns, frame.info.sensor_ts_ns, frame.info.exposure_us,
                           frame.md.analogue_gain, frame.md.digital_gain, static_cast<uint32_t>(write_ms)};
        append_line(data / "latency.csv", pt::to_csv_line(rec), pt::csv_header());  // also syncs /data
      });
    }

    camera.stop();
    queue.drain();
    sync_data();
    ::sync();
    led.set(pt::LedState::Off);
  } catch (const std::exception& e) {
    std::cerr << "fatal: " << e.what() << '\n';
    try {
      pt::StatusLed led(kGpioChip, kLedLine);
      led.set(pt::LedState::Error);
      std::this_thread::sleep_for(seconds(2));
    } catch (...) {
    }
    return 1;
  }
  return 0;
}
