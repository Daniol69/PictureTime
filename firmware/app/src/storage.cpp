#include "storage.h"

#include <cctype>
#include <cstdio>
#include <stdexcept>

namespace pt {

int next_photo_index(const std::vector<std::string>& filenames) {
  int best = 0;
  for (const auto& name : filenames) {
    // Exactly "PT_" + 5 digits + ".DNG", case-insensitive.
    if (name.size() != 12) continue;
    auto up = [&](size_t i) { return static_cast<char>(std::toupper(static_cast<unsigned char>(name[i]))); };
    if (up(0) != 'P' || up(1) != 'T' || name[2] != '_') continue;
    if (name[8] != '.' || up(9) != 'D' || up(10) != 'N' || up(11) != 'G') continue;
    int n = 0;
    bool digits = true;
    for (size_t i = 3; i < 8; ++i) {
      if (!std::isdigit(static_cast<unsigned char>(name[i]))) digits = false;
      n = n * 10 + (name[i] - '0');
    }
    if (digits && n > best) best = n;
  }
  if (best >= 99999) throw std::runtime_error("photo counter exhausted (PT_99999.DNG reached)");
  return best + 1;
}

std::string photo_filename(int index) {
  char buf[16];
  std::snprintf(buf, sizeof buf, "PT_%05d.DNG", index);
  return buf;
}

bool enough_space(uint64_t free_bytes, size_t pending_shots) {
  return free_bytes >= kMinFreeBytes + (static_cast<uint64_t>(pending_shots) + 1) * kShotBytes;
}

std::vector<std::string> stale_temp_files(const std::vector<std::string>& filenames) {
  std::vector<std::string> out;
  for (const auto& name : filenames) {
    if (name.size() <= 4) continue;
    std::string ext = name.substr(name.size() - 4);
    for (auto& c : ext) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    if (ext == ".tmp") out.push_back(name);
  }
  return out;
}

bool usable_data_mount(uint64_t data_dev, uint64_t root_dev, bool read_only) {
  return data_dev != root_dev && !read_only;
}

}  // namespace pt
