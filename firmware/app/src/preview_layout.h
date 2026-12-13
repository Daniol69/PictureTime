#pragma once

namespace pt {

struct Rect {
  int x = 0, y = 0, w = 0, h = 0;
};

// Largest rectangle with the source's aspect ratio that fits the destination, centred.
// Sizes and offsets are even (YUV 4:2:0 planes). Empty if either size is not positive.
Rect fit_rect(int src_w, int src_h, int dst_w, int dst_h);

}  // namespace pt
