#pragma once
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <map>
#include <memory>
#include <mutex>
#include <optional>
#include <vector>

#include <libcamera/libcamera.h>

#include "dng_writer.h"
#include "exposure.h"
#include "settings.h"

namespace pt {

struct CapturedFrame {
  std::vector<uint8_t> pixels;
  RawImage image;  // image.data points into pixels
  FrameInfo info;
  DngMetadata md;
};

// Streams the full-resolution raw sensor output continuously (plus a small
// processed stream so the ISP runs auto-exposure and white balance).
class CaptureSession {
 public:
  explicit CaptureSession(const Settings& settings);
  ~CaptureSession();
  CaptureSession(const CaptureSession&) = delete;
  CaptureSession& operator=(const CaptureSession&) = delete;

  void start();
  // Blocks until `count` requests have completed since start(); false on timeout.
  bool wait_completed(int count, std::chrono::milliseconds timeout);
  // First frame whose exposure began at or after the press.
  std::optional<CapturedFrame> wait_frame_after(uint64_t press_ts_ns, std::chrono::milliseconds timeout);
  void stop();

 private:
  void on_request_completed(libcamera::Request* request);
  CapturedFrame copy_frame(libcamera::Request* request, const FrameInfo& info);

  Settings settings_;
  std::unique_ptr<libcamera::CameraManager> manager_;
  std::shared_ptr<libcamera::Camera> camera_;
  std::unique_ptr<libcamera::CameraConfiguration> config_;
  std::unique_ptr<libcamera::FrameBufferAllocator> allocator_;
  std::vector<std::unique_ptr<libcamera::Request>> requests_;
  std::map<int, std::pair<uint8_t*, size_t>> mapped_;  // dmabuf fd -> mapping
  libcamera::Stream* raw_stream_ = nullptr;
  BayerOrder order_ = BayerOrder::RGGB;
  bool packed_ = true;
  std::atomic<bool> running_{false};

  std::mutex mu_;
  std::condition_variable cv_;
  int completed_ = 0;
  bool waiting_ = false;
  uint64_t press_ts_ns_ = 0;
  std::optional<CapturedFrame> result_;
};

}  // namespace pt
