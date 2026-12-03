#pragma once
#include <cstdint>
#include <string>
#include <vector>

namespace pt {

constexpr uint64_t kMinFreeBytes = 64ull * 1024 * 1024;

// 1 + largest N among names "PT_NNNNN.DNG" (case-insensitive); 1 if none.
// Throws std::runtime_error past 99999.
int next_photo_index(const std::vector<std::string>& filenames);

std::string photo_filename(int index);  // 42 -> "PT_00042.DNG"

bool enough_space(uint64_t free_bytes);

}  // namespace pt
