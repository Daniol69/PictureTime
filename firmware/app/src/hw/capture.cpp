#include "hw/capture.h"

#include <sys/mman.h>

#include <algorithm>
#include <cstring>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <thread>

namespace pt {

using namespace libcamera;

namespace {

constexpr unsigned kBuffers = 4;
const Size kRawSize{4056, 3040};
const Size kViewfinderSize{640, 480};

struct FormatInfo {
  PixelFormat format;
  BayerOrder order;
  bool packed;
};

const FormatInfo kRawFormats[] = {
    {formats::SRGGB12_CSI2P, BayerOrder::RGGB, true}, {formats::SGRBG12_CSI2P, BayerOrder::GRBG, true},
    {formats::SGBRG12_CSI2P, BayerOrder::GBRG, true}, {formats::SBGGR12_CSI2P, BayerOrder::BGGR, true},
    {formats::SRGGB12, BayerOrder::RGGB, false},      {formats::SGRBG12, BayerOrder::GRBG, false},
    {formats::SGBRG12, BayerOrder::GBRG, false},      {formats::SBGGR12, BayerOrder::BGGR, false},
};

std::string now_exif_datetime() {
  std::time_t t = std::time(nullptr);
  std::tm tm{};
  localtime_r(&t, &tm);
  char buf[32];
  std::strftime(buf, sizeof buf, "%Y:%m:%d %H:%M:%S", &tm);
  return buf;
}

}  // namespace

CaptureSession::CaptureSession(const Settings& settings) : settings_(settings) {
  manager_ = std::make_unique<CameraManager>();
  if (manager_->start() != 0) throw std::runtime_error("camera manager failed to start");
  // The sensor can finish probing a little after boot: retry for up to 3 s.
  for (int i = 0; i < 30 && manager_->cameras().empty(); ++i)
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
  if (manager_->cameras().empty()) throw std::runtime_error("no camera detected");
  camera_ = manager_->cameras().front();
  if (camera_->acquire() != 0) throw std::runtime_error("camera busy");

  config_ = camera_->generateConfiguration({StreamRole::Raw, StreamRole::Viewfinder});
  if (!config_ || config_->size() != 2) throw std::runtime_error("cannot configure raw + viewfinder streams");
  StreamConfiguration& raw = config_->at(0);
  raw.pixelFormat = formats::SRGGB12_CSI2P;
  raw.size = kRawSize;
  raw.bufferCount = kBuffers;
  StreamConfiguration& vf = config_->at(1);
  vf.pixelFormat = formats::YUV420;
  vf.size = kViewfinderSize;
  vf.bufferCount = kBuffers;
  if (config_->validate() == CameraConfiguration::Invalid) throw std::runtime_error("invalid camera configuration");
  if (camera_->configure(config_.get()) != 0) throw std::runtime_error("camera configure failed");

  const auto* fmt = std::find_if(std::begin(kRawFormats), std::end(kRawFormats),
                                 [&](const FormatInfo& f) { return f.format == raw.pixelFormat; });
  if (fmt == std::end(kRawFormats))
    throw std::runtime_error("unsupported raw format " + raw.pixelFormat.toString());
  order_ = fmt->order;
  packed_ = fmt->packed;
  raw_stream_ = raw.stream();
  vf_stream_ = vf.stream();
  std::cerr << "raw stream: " << raw.toString() << " stride " << raw.stride << '\n';

  allocator_ = std::make_unique<FrameBufferAllocator>(camera_);
  for (StreamConfiguration& cfg : *config_) {
    if (allocator_->allocate(cfg.stream()) < 0) throw std::runtime_error("buffer allocation failed");
  }
  for (unsigned i = 0; i < kBuffers; ++i) {
    std::unique_ptr<Request> request = camera_->createRequest(i);
    if (!request) throw std::runtime_error("cannot create request");
    for (StreamConfiguration& cfg : *config_) {
      const auto& buffers = allocator_->buffers(cfg.stream());
      if (request->addBuffer(cfg.stream(), buffers[i].get()) != 0) throw std::runtime_error("addBuffer failed");
    }
    requests_.push_back(std::move(request));
  }
  // Map every raw buffer once (all planes of a buffer share one dmabuf).
  for (const auto& buffer : allocator_->buffers(raw_stream_)) {
    for (const FrameBuffer::Plane& plane : buffer->planes()) {
      const int fd = plane.fd.get();
      if (mapped_.count(fd)) continue;
      size_t length = 0;
      for (const FrameBuffer::Plane& p : buffer->planes())
        if (p.fd.get() == fd) length = std::max<size_t>(length, p.offset + p.length);
      void* addr = mmap(nullptr, length, PROT_READ, MAP_SHARED, fd, 0);
      if (addr == MAP_FAILED) throw std::runtime_error("mmap of raw buffer failed");
      mapped_[fd] = {static_cast<uint8_t*>(addr), length};
    }
  }
  camera_->requestCompleted.connect(this, &CaptureSession::on_request_completed);
}

CaptureSession::~CaptureSession() {
  stop();
  for (auto& [fd, m] : mapped_) munmap(m.first, m.second);
  requests_.clear();
  allocator_.reset();
  if (camera_) camera_->release();
  camera_.reset();
  if (manager_) manager_->stop();
}

void CaptureSession::start() {
  ControlList controls(controls::controls);
  if (settings_.shutter_us) {
    const int64_t exp = *settings_.shutter_us;
    controls.set(controls::ExposureTime, static_cast<int32_t>(exp));
    // Long exposures need a frame duration at least as long as the exposure.
    const int64_t max_frame = std::max<int64_t>(100000, exp + 20000);
    controls.set(controls::FrameDurationLimits, Span<const int64_t, 2>({int64_t{0}, max_frame}));
  }
  if (settings_.iso) controls.set(controls::AnalogueGain, iso_to_gain(*settings_.iso).analogue);
  // Auto shutter: the tuning file's "short" profile caps the exposure at 1/30 s (33333 us).
  if (!settings_.shutter_us) controls.set(controls::AeExposureMode, controls::ExposureShort);

  if (camera_->start(&controls) != 0) throw std::runtime_error("camera start failed");
  running_ = true;
  for (auto& request : requests_) {
    if (camera_->queueRequest(request.get()) != 0) throw std::runtime_error("queueRequest failed");
  }
}

bool CaptureSession::wait_completed(int count, std::chrono::milliseconds timeout) {
  std::unique_lock<std::mutex> lock(mu_);
  return cv_.wait_for(lock, timeout, [&] { return completed_ >= count; });
}

std::optional<CapturedFrame> CaptureSession::wait_frame_after(uint64_t press_ts_ns,
                                                              std::chrono::milliseconds timeout) {
  std::unique_lock<std::mutex> lock(mu_);
  result_.reset();
  press_ts_ns_ = press_ts_ns;
  waiting_ = true;
  const bool got = cv_.wait_for(lock, timeout, [&] { return result_.has_value(); });
  waiting_ = false;
  if (!got) return std::nullopt;
  std::optional<CapturedFrame> out = std::move(result_);
  result_.reset();
  return out;
}

void CaptureSession::stop() {
  if (!running_) return;
  running_ = false;
  camera_->stop();
  camera_->requestCompleted.disconnect(this);
  on_screen_ = nullptr;
}

CapturedFrame CaptureSession::copy_frame(Request* request, const FrameInfo& info) {
  const StreamConfiguration& cfg = config_->at(0);
  FrameBuffer* buffer = request->buffers().at(raw_stream_);
  const FrameBuffer::Plane& plane = buffer->planes()[0];
  const auto& m = mapped_.at(plane.fd.get());
  const size_t bytes = static_cast<size_t>(cfg.stride) * cfg.size.height;

  CapturedFrame f;
  f.pixels.assign(m.first + plane.offset, m.first + plane.offset + bytes);
  f.image = RawImage{cfg.size.width, cfg.size.height, cfg.stride, order_, 12, packed_, f.pixels.data()};
  f.info = info;

  const ControlList& md = request->metadata();
  f.md.exposure_us = info.exposure_us;
  f.md.analogue_gain = md.get(controls::AnalogueGain).value_or(1.0f);
  // Fixed ISO above the analogue maximum: the extra gain is ours to record. Auto: the AGC's own digital gain.
  f.md.digital_gain = settings_.iso ? iso_to_gain(*settings_.iso).digital
                                    : md.get(controls::DigitalGain).value_or(1.0f);
  f.md.colour_gains = {1.0f, 1.0f};
  if (auto g = md.get(controls::ColourGains)) f.md.colour_gains = {(*g)[0], (*g)[1]};
  f.md.ccm = {1, 0, 0, 0, 1, 0, 0, 0, 1};
  if (auto c = md.get(controls::ColourCorrectionMatrix))
    for (int i = 0; i < 9; ++i) f.md.ccm[i] = (*c)[i];
  f.md.black_level = 256;
  if (auto b = md.get(controls::SensorBlackLevels)) f.md.black_level = static_cast<uint32_t>((*b)[0]) >> 4;
  f.md.datetime = now_exif_datetime();
  return f;
}

void CaptureSession::on_request_completed(Request* request) {
  if (request->status() == Request::RequestCancelled) return;

  const ControlList& md = request->metadata();
  FrameInfo info{};
  info.sensor_ts_ns = static_cast<uint64_t>(md.get(controls::SensorTimestamp).value_or(0));
  info.exposure_us = static_cast<uint32_t>(md.get(controls::ExposureTime).value_or(0));
  info.sequence = request->sequence();

  {
    std::unique_lock<std::mutex> lock(mu_);
    ++completed_;
    if (waiting_ && !result_ && exposure_started_after(info, press_ts_ns_)) {
      lock.unlock();
      CapturedFrame frame = copy_frame(request, info);
      lock.lock();
      if (waiting_ && !result_) result_ = std::move(frame);
    }
  }
  cv_.notify_all();

  if (!running_) return;
  if (preview_ && show_preview(request)) {
    // The new frame is on screen: the one it replaced can go back to the camera.
    std::swap(request, on_screen_);
    if (!request) return;
  }
  request->reuse(Request::ReuseBuffers);
  camera_->queueRequest(request);
}

bool CaptureSession::show_preview(Request* request) {
  const StreamConfiguration& cfg = config_->at(1);
  FrameBuffer* buffer = request->findBuffer(vf_stream_);
  if (!buffer || buffer->planes().size() < 3) return false;
  YuvPlane planes[3];
  for (int i = 0; i < 3; ++i) {
    const FrameBuffer::Plane& p = buffer->planes()[i];
    planes[i].fd = p.fd.get();
    planes[i].offset = p.offset;
    planes[i].pitch = i == 0 ? cfg.stride : cfg.stride / 2;
  }
  return preview_->show(planes, cfg.size.width, cfg.size.height);
}

}  // namespace pt
