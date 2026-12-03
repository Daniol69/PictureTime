#include <gtest/gtest.h>
#include <stdexcept>
#include "storage.h"

TEST(Storage, NextIndex) {
  EXPECT_EQ(pt::next_photo_index({}), 1);
  EXPECT_EQ(pt::next_photo_index({"PT_00007.DNG", "pt_00012.dng", "notes.txt", "PT_00003.DNG.tmp", "PT_0004.DNG"}), 13);
  EXPECT_THROW(pt::next_photo_index({"PT_99999.DNG"}), std::runtime_error);
}

TEST(Storage, FilenameAndSpace) {
  EXPECT_EQ(pt::photo_filename(42), "PT_00042.DNG");
  EXPECT_EQ(pt::photo_filename(99999), "PT_99999.DNG");
  EXPECT_FALSE(pt::enough_space(64ull * 1024 * 1024 - 1));
  EXPECT_TRUE(pt::enough_space(64ull * 1024 * 1024));
}
