#include "hw/drm_preview.h"

#include <drm_fourcc.h>
#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>
#include <xf86drm.h>

#include <cstring>

namespace pt {

namespace {

// DRM objects are C structs freed by their own functions.
struct Resources {
  drmModeRes* p;
  ~Resources() { if (p) drmModeFreeResources(p); }
};
struct Connector {
  drmModeConnector* p;
  ~Connector() { if (p) drmModeFreeConnector(p); }
};
struct Encoder {
  drmModeEncoder* p;
  ~Encoder() { if (p) drmModeFreeEncoder(p); }
};
struct PlaneRes {
  drmModePlaneRes* p;
  ~PlaneRes() { if (p) drmModeFreePlaneResources(p); }
};
struct Plane {
  drmModePlane* p;
  ~Plane() { if (p) drmModeFreePlane(p); }
};

uint64_t plane_type(int fd, uint32_t plane_id) {
  uint64_t type = DRM_PLANE_TYPE_OVERLAY;
  drmModeObjectProperties* props = drmModeObjectGetProperties(fd, plane_id, DRM_MODE_OBJECT_PLANE);
  if (!props) return type;
  for (uint32_t i = 0; i < props->count_props; ++i) {
    drmModePropertyRes* prop = drmModeGetProperty(fd, props->props[i]);
    if (prop && std::strcmp(prop->name, "type") == 0) type = props->prop_values[i];
    if (prop) drmModeFreeProperty(prop);
  }
  drmModeFreeObjectProperties(props);
  return type;
}

}  // namespace

std::unique_ptr<DrmPreview> DrmPreview::open(std::string& why) {
  why = "no /dev/dri/card* device";
  for (int i = 0; i < 4; ++i) {
    std::unique_ptr<DrmPreview> p(new DrmPreview());
    if (p->init("/dev/dri/card" + std::to_string(i), why)) return p;
  }
  return nullptr;
}

bool DrmPreview::init(const std::string& path, std::string& why) {
  fd_ = ::open(path.c_str(), O_RDWR | O_CLOEXEC);
  if (fd_ < 0) return false;  // keep the previous reason: this card number does not exist
  device_ = path;
  drmSetClientCap(fd_, DRM_CLIENT_CAP_UNIVERSAL_PLANES, 1);

  Resources res{drmModeGetResources(fd_)};
  if (!res.p) {
    why = path + ": not a display device";
    return false;
  }
  int crtc_index = -1;
  for (int c = 0; c < res.p->count_connectors && crtc_index < 0; ++c) {
    Connector conn{drmModeGetConnector(fd_, res.p->connectors[c])};
    if (!conn.p || conn.p->connection != DRM_MODE_CONNECTED || conn.p->count_modes == 0) continue;
    mode_ = conn.p->modes[0];
    for (int m = 0; m < conn.p->count_modes; ++m)
      if (conn.p->modes[m].type & DRM_MODE_TYPE_PREFERRED) mode_ = conn.p->modes[m];
    // A CRTC this connector can drive: its current encoder's, else the first one allowed.
    for (int e = 0; e < conn.p->count_encoders && crtc_index < 0; ++e) {
      Encoder enc{drmModeGetEncoder(fd_, conn.p->encoders[e])};
      if (!enc.p) continue;
      for (int k = 0; k < res.p->count_crtcs; ++k) {
        if (!(enc.p->possible_crtcs & (1u << k))) continue;
        if (crtc_index < 0 || res.p->crtcs[k] == enc.p->crtc_id) crtc_index = k;
      }
    }
    if (crtc_index >= 0) connector_id_ = conn.p->connector_id;
  }
  if (crtc_index < 0) {
    why = path + ": no screen connected";
    return false;
  }
  crtc_id_ = res.p->crtcs[crtc_index];

  // A plane on that CRTC that takes YUV420, an overlay one if there is one.
  PlaneRes planes{drmModeGetPlaneResources(fd_)};
  uint64_t best_type = 0;
  for (uint32_t i = 0; planes.p && i < planes.p->count_planes; ++i) {
    Plane pl{drmModeGetPlane(fd_, planes.p->planes[i])};
    if (!pl.p || !(pl.p->possible_crtcs & (1u << crtc_index))) continue;
    bool yuv = false;
    for (uint32_t f = 0; f < pl.p->count_formats; ++f) yuv |= pl.p->formats[f] == DRM_FORMAT_YUV420;
    if (!yuv) continue;
    const uint64_t type = plane_type(fd_, pl.p->plane_id);
    if (!plane_id_ || (type == DRM_PLANE_TYPE_OVERLAY && best_type != DRM_PLANE_TYPE_OVERLAY)) {
      plane_id_ = pl.p->plane_id;
      best_type = type;
    }
  }
  if (!plane_id_) {
    why = path + ": no display plane takes YUV420";
    return false;
  }
  return fill_black_screen(why);
}

bool DrmPreview::fill_black_screen(std::string& why) {
  // The CRTC needs a framebuffer to light the screen: a black one, under the preview plane.
  drm_mode_create_dumb create{};
  create.width = mode_.hdisplay;
  create.height = mode_.vdisplay;
  create.bpp = 32;
  if (drmIoctl(fd_, DRM_IOCTL_MODE_CREATE_DUMB, &create) != 0) {
    why = device_ + ": cannot allocate a screen buffer";
    return false;
  }
  black_handle_ = create.handle;
  drm_mode_map_dumb map{};
  map.handle = create.handle;
  if (drmIoctl(fd_, DRM_IOCTL_MODE_MAP_DUMB, &map) == 0) {
    void* mem = mmap(nullptr, create.size, PROT_WRITE, MAP_SHARED, fd_, static_cast<off_t>(map.offset));
    if (mem != MAP_FAILED) {
      std::memset(mem, 0, create.size);
      munmap(mem, create.size);
    }
  }
  if (drmModeAddFB(fd_, create.width, create.height, 24, 32, create.pitch, create.handle, &black_fb_) != 0 ||
      drmModeSetCrtc(fd_, crtc_id_, black_fb_, 0, 0, &connector_id_, 1, &mode_) != 0) {
    why = device_ + ": cannot set the screen mode";
    return false;
  }
  return true;
}

bool DrmPreview::show(const YuvPlane planes[3], uint32_t width, uint32_t height) {
  auto it = fbs_.find(planes[0].fd);
  if (it == fbs_.end()) {
    uint32_t handles[4] = {}, pitches[4] = {}, offsets[4] = {};
    for (int i = 0; i < 3; ++i) {
      if (drmPrimeFDToHandle(fd_, planes[i].fd, &handles[i]) != 0) return false;
      pitches[i] = planes[i].pitch;
      offsets[i] = planes[i].offset;
    }
    uint32_t fb = 0;
    if (drmModeAddFB2(fd_, width, height, DRM_FORMAT_YUV420, handles, pitches, offsets, &fb, 0) != 0)
      return false;
    it = fbs_.emplace(planes[0].fd, fb).first;
  }
  const Rect dst = fit_rect(static_cast<int>(width), static_cast<int>(height), mode_.hdisplay, mode_.vdisplay);
  return drmModeSetPlane(fd_, plane_id_, crtc_id_, it->second, 0, dst.x, dst.y, static_cast<uint32_t>(dst.w),
                         static_cast<uint32_t>(dst.h), 0, 0, width << 16, height << 16) == 0;
}

void DrmPreview::forget_buffers() {
  if (fd_ < 0) return;
  if (plane_id_ && crtc_id_) drmModeSetPlane(fd_, plane_id_, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
  for (const auto& [dmabuf, fb] : fbs_) drmModeRmFB(fd_, fb);
  fbs_.clear();
}

DrmPreview::~DrmPreview() {
  if (fd_ < 0) return;
  forget_buffers();
  if (black_fb_) drmModeRmFB(fd_, black_fb_);
  if (black_handle_) {
    drm_mode_destroy_dumb destroy{};
    destroy.handle = black_handle_;
    drmIoctl(fd_, DRM_IOCTL_MODE_DESTROY_DUMB, &destroy);
  }
  ::close(fd_);
}

}  // namespace pt
