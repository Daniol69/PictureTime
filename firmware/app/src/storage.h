#pragma once
#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace pt {

constexpr uint64_t kMinFreeBytes = 64ull * 1024 * 1024;

// 1 + largest N among names "PT_NNNNN.DNG" (case-insensitive); 1 if none.
// Throws std::runtime_error past 99999.
int next_photo_index(const std::vector<std::string>& filenames);

std::string photo_filename(int index);  // 42 -> "PT_00042.DNG"

constexpr uint64_t kShotBytes = 26ull * 1024 * 1024;  // one full-resolution DNG (~24.7 MB) rounded up

// True if there is room for one more shot on top of `pending_shots` not yet written,
// while keeping kMinFreeBytes free.
bool enough_space(uint64_t free_bytes, size_t pending_shots);

// Names ending in ".tmp" (any case): leftovers of writes interrupted by a power cut.
std::vector<std::string> stale_temp_files(const std::vector<std::string>& filenames);

// /data is usable only if it is a separate filesystem from / and writable.
bool usable_data_mount(uint64_t data_dev, uint64_t root_dev, bool read_only);

}  // namespace pt
