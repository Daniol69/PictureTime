#include <gtest/gtest.h>
#include "press_queue.h"

TEST(PressQueue, EveryDistinctPressIsServedInOrder) {
  pt::PressQueue q;
  q.add(1'000'000'000);
  q.add(1'400'000'000);
  q.add(1'900'000'000);
  EXPECT_EQ(*q.pop(), 1'000'000'000u);
  EXPECT_EQ(*q.pop(), 1'400'000'000u);
  EXPECT_EQ(*q.pop(), 1'900'000'000u);
  EXPECT_FALSE(q.pop());
  EXPECT_TRUE(q.empty());
}

TEST(PressQueue, PressesWithin30msMerge) {
  pt::PressQueue q;
  q.add(1'000'000'000);
  q.add(1'020'000'000);  // 20 ms later: same press
  q.add(1'031'000'000);  // 11 ms after the previous event: still the same press
  q.add(1'100'000'000);  // 69 ms later: a new press
  EXPECT_EQ(*q.pop(), 1'000'000'000u);
  EXPECT_EQ(*q.pop(), 1'100'000'000u);
  EXPECT_FALSE(q.pop());
}

TEST(PressQueue, MergeWorksAcrossPops) {
  pt::PressQueue q;
  q.add(1'000'000'000);
  EXPECT_EQ(*q.pop(), 1'000'000'000u);
  q.add(1'010'000'000);  // bounce arriving after the first press was served
  EXPECT_FALSE(q.pop());
}
