#pragma once
#include <cstdint>
#include <map>
#include <memory>
#include <string>

#include <xf86drmMode.h>

#include "preview_layout.h"

namespace pt {

// One plane of a YUV 4:2:0 frame held in a dmabuf (libcamera FrameBuffer plane).
struct YuvPlane {
  int fd = -1;
  uint32_t offset = 0;
  uint32_t pitch = 0;
};

// Live preview on a screen through DRM/KMS (Pi HDMI output today; the eyepiece micro-OLED
// takes an HDMI input too). Frames are shown without copying: the camera's own buffer is
// scanned out by a hardware plane, scaled to fit the screen.
class DrmPreview {
 public:
  // First DRM device with a connected screen; nullptr (with the reason in `why`) if none.
  static std::unique_ptr<DrmPreview> open(std::string& why);
  ~DrmPreview();
  DrmPreview(const DrmPreview&) = delete;
  DrmPreview& operator=(const DrmPreview&) = delete;

  // Puts a YUV420 frame of the given size on screen. False if the display refused it.
  bool show(const YuvPlane planes[3], uint32_t width, uint32_t height);

  // Takes the frame off the screen and drops every buffer it knows: call before the camera's
  // buffers are freed (sensor mode change). The screen stays black until the next show().
  void forget_buffers();

  uint32_t screen_width() const { return mode_.hdisplay; }
  uint32_t screen_height() const { return mode_.vdisplay; }
  const std::string& device() const { return device_; }

 private:
  DrmPreview() = default;
  bool init(const std::string& path, std::string& why);
  bool fill_black_screen(std::string& why);

  int fd_ = -1;
  std::string device_;
  uint32_t connector_id_ = 0;
  uint32_t crtc_id_ = 0;
  uint32_t plane_id_ = 0;
  drmModeModeInfo mode_{};
  uint32_t black_handle_ = 0;
  uint32_t black_fb_ = 0;
  std::map<int, uint32_t> fbs_;  // camera dmabuf fd -> DRM framebuffer, made once per buffer
};

}  // namespace pt
