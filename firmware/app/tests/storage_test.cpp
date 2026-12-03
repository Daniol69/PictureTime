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
}

TEST(Storage, SpaceAccountsForQueuedShots) {
  const uint64_t mib = 1024 * 1024;
  EXPECT_TRUE(pt::enough_space(64 * mib + 26 * mib, 0));
  EXPECT_FALSE(pt::enough_space(64 * mib + 26 * mib - 1, 0));
  // 70 MiB free, 0 queued: no room (needs 90); 3 shots queued need 64 + 4*26 = 168.
  EXPECT_FALSE(pt::enough_space(70 * mib, 0));
  EXPECT_TRUE(pt::enough_space(168 * mib, 3));
  EXPECT_FALSE(pt::enough_space(167 * mib, 3));
}

TEST(Storage, StaleTempFiles) {
  auto stale = pt::stale_temp_files({"PT_00001.DNG", "PT_00002.DNG.tmp", "x.TMP", "tmp", "a.tmp.DNG"});
  EXPECT_EQ(stale, (std::vector<std::string>{"PT_00002.DNG.tmp", "x.TMP"}));
}

TEST(Storage, UsableDataMount) {
  EXPECT_TRUE(pt::usable_data_mount(/*data*/ 0xb303, /*root*/ 0xb302, /*ro*/ false));
  EXPECT_FALSE(pt::usable_data_mount(0xb302, 0xb302, false));  // not mounted: same fs as /
  EXPECT_FALSE(pt::usable_data_mount(0xb303, 0xb302, true));   // mounted read-only
}
