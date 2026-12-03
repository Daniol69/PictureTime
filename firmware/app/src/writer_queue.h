#pragma once
#include <condition_variable>
#include <cstddef>
#include <deque>
#include <functional>
#include <mutex>
#include <thread>

namespace pt {

// Single background thread running jobs in order. push() blocks while
// pending() >= capacity (pending counts the running job too).
class WriterQueue {
 public:
  explicit WriterQueue(size_t capacity);
  ~WriterQueue();  // runs remaining jobs, then joins
  WriterQueue(const WriterQueue&) = delete;
  WriterQueue& operator=(const WriterQueue&) = delete;

  void push(std::function<void()> job);
  void drain();  // blocks until no job is pending
  size_t pending() const;
  size_t failures() const;  // number of jobs that threw since construction

 private:
  void run();

  const size_t capacity_;
  mutable std::mutex mu_;
  std::condition_variable has_job_;
  std::condition_variable has_room_;
  std::condition_variable empty_;
  std::deque<std::function<void()>> jobs_;
  size_t pending_ = 0;
  size_t failures_ = 0;
  bool stopping_ = false;
  std::thread worker_;
};

}  // namespace pt
