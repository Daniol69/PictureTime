#include "preview_layout.h"

#include <cstdint>

namespace pt {

Rect fit_rect(int src_w, int src_h, int dst_w, int dst_h) {
  if (src_w <= 0 || src_h <= 0 || dst_w <= 0 || dst_h <= 0) return {};
  int w = dst_w, h = dst_h;
  // Compare aspect ratios without floating point: src_w/src_h vs dst_w/dst_h.
  if (int64_t{src_w} * dst_h > int64_t{dst_w} * src_h) {
    h = static_cast<int>(int64_t{dst_w} * src_h / src_w);  // wider source: full width
  } else {
    w = static_cast<int>(int64_t{dst_h} * src_w / src_h);  // taller source: full height
  }
  w &= ~1;
  h &= ~1;
  return Rect{((dst_w - w) / 2) & ~1, ((dst_h - h) / 2) & ~1, w, h};
}

}  // namespace pt
