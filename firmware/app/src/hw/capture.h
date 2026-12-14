#pragma once
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <deque>
#include <map>
#include <memory>
#include <mutex>
#include <optional>
#include <vector>

#include <libcamera/libcamera.h>

#include "dng_writer.h"
#include "exposure.h"
#include "hw/drm_preview.h"
#include "settings.h"

namespace pt {

struct CapturedFrame {
  std::vector<uint8_t> pixels;
  RawImage image;  // image.data points into pixels
  FrameInfo info;
  DngMetadata md;
};

// Full: 4056 x 3040 raw, about 10 frames/s. Fast: 2028 x 1520 (2 x 2 binned), about 40 frames/s.
enum class SensorMode { Full, Fast };

// Streams the sensor's raw output continuously (plus a small processed stream so the ISP runs
// auto-exposure and white balance, which is also the live preview).
class CaptureSession {
 public:
  CaptureSession(const Settings& settings, SensorMode mode);
  ~CaptureSession();
  CaptureSession(const CaptureSession&) = delete;
  CaptureSession& operator=(const CaptureSession&) = delete;

  // Shows the small processed stream live on this screen (call before start()). The frame on
  // screen keeps its buffers until the next one replaces it.
  void set_preview(DrmPreview* preview) { preview_ = preview; }

  void start();
  // Blocks until `count` requests have completed since construction; false on timeout.
  bool wait_completed(int count, std::chrono::milliseconds timeout);
  int completed();
  // First frame whose exposure began at or after the press.
  std::optional<CapturedFrame> wait_frame_after(uint64_t press_ts_ns, std::chrono::milliseconds timeout);
  // Stops, reconfigures the sensor in the other mode and starts again (capture = switch).
  void switch_mode(SensorMode mode);
  void stop();

  // Frame rate over the last frames, and the exposure of the last one (for the switch log).
  double recent_fps();
  uint32_t last_exposure_us();
  float last_gain();

 private:
  void configure(SensorMode mode);
  void release_buffers();
  void on_request_completed(libcamera::Request* request);
  CapturedFrame copy_frame(libcamera::Request* request, const FrameInfo& info);
  bool show_preview(libcamera::Request* request);

  Settings settings_;
  SensorMode mode_ = SensorMode::Full;
  std::unique_ptr<libcamera::CameraManager> manager_;
  std::shared_ptr<libcamera::Camera> camera_;
  std::unique_ptr<libcamera::CameraConfiguration> config_;
  std::unique_ptr<libcamera::FrameBufferAllocator> allocator_;
  std::vector<std::unique_ptr<libcamera::Request>> requests_;
  std::map<int, std::pair<uint8_t*, size_t>> mapped_;  // dmabuf fd -> mapping
  libcamera::Stream* raw_stream_ = nullptr;
  libcamera::Stream* vf_stream_ = nullptr;
  BayerOrder order_ = BayerOrder::RGGB;
  bool packed_ = true;
  std::atomic<bool> running_{false};
  DrmPreview* preview_ = nullptr;
  libcamera::Request* on_screen_ = nullptr;  // completion thread only (or while stopped)

  std::mutex mu_;
  std::condition_variable cv_;
  int completed_ = 0;
  bool waiting_ = false;
  uint64_t press_ts_ns_ = 0;
  std::optional<CapturedFrame> result_;
  std::deque<uint64_t> recent_ts_;  // sensor timestamps of the last frames
  uint32_t last_exposure_us_ = 0;
  float last_gain_ = 1.0f;
};

}  // namespace pt
