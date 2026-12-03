#include <gtest/gtest.h>

#include <atomic>
#include <chrono>
#include <future>
#include <stdexcept>
#include <vector>

#include "writer_queue.h"

using namespace std::chrono_literals;

TEST(WriterQueue, RunsJobsInOrder) {
  std::vector<int> seen;
  pt::WriterQueue q(3);
  for (int i = 1; i <= 3; ++i) q.push([&seen, i] { seen.push_back(i); });
  q.drain();
  EXPECT_EQ(seen, (std::vector<int>{1, 2, 3}));
  EXPECT_EQ(q.pending(), 0u);
}

TEST(WriterQueue, PushBlocksWhenFullThenResumes) {
  pt::WriterQueue q(1);
  std::promise<void> release;
  auto gate = release.get_future().share();
  std::atomic<bool> b_ran{false};
  q.push([gate] { gate.wait(); });

  auto pusher = std::async(std::launch::async, [&] { q.push([&] { b_ran = true; }); });
  EXPECT_EQ(pusher.wait_for(100ms), std::future_status::timeout);  // blocked: queue full

  release.set_value();
  EXPECT_EQ(pusher.wait_for(2s), std::future_status::ready);
  q.drain();
  EXPECT_TRUE(b_ran);
  EXPECT_EQ(q.pending(), 0u);
}

TEST(WriterQueue, DestructorFinishesPendingJobs) {
  std::atomic<int> count{0};
  {
    pt::WriterQueue q(3);
    for (int i = 0; i < 3; ++i) q.push([&] { std::this_thread::sleep_for(5ms); ++count; });
  }
  EXPECT_EQ(count, 3);
}

TEST(WriterQueue, ThrowingJobDoesNotStopQueue) {
  std::atomic<bool> second{false};
  pt::WriterQueue q(2);
  q.push([] { throw std::runtime_error("boom"); });
  q.push([&] { second = true; });
  q.drain();
  EXPECT_TRUE(second);
  EXPECT_EQ(q.failures(), 1u);
}
