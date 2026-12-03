#include "writer_queue.h"

#include <exception>
#include <iostream>

namespace pt {

WriterQueue::WriterQueue(size_t capacity)
    : capacity_(capacity == 0 ? 1 : capacity), worker_([this] { run(); }) {}

WriterQueue::~WriterQueue() {
  {
    std::lock_guard<std::mutex> lock(mu_);
    stopping_ = true;
  }
  has_job_.notify_all();
  worker_.join();
}

void WriterQueue::push(std::function<void()> job) {
  std::unique_lock<std::mutex> lock(mu_);
  has_room_.wait(lock, [this] { return pending_ < capacity_; });
  jobs_.push_back(std::move(job));
  ++pending_;
  lock.unlock();
  has_job_.notify_one();
}

void WriterQueue::drain() {
  std::unique_lock<std::mutex> lock(mu_);
  empty_.wait(lock, [this] { return pending_ == 0; });
}

size_t WriterQueue::failures() const {
  std::lock_guard<std::mutex> lock(mu_);
  return failures_;
}

size_t WriterQueue::pending() const {
  std::lock_guard<std::mutex> lock(mu_);
  return pending_;
}

void WriterQueue::run() {
  for (;;) {
    std::function<void()> job;
    {
      std::unique_lock<std::mutex> lock(mu_);
      has_job_.wait(lock, [this] { return stopping_ || !jobs_.empty(); });
      if (jobs_.empty()) return;  // stopping and nothing left
      job = std::move(jobs_.front());
      jobs_.pop_front();
    }
    bool failed = false;
    try {
      job();
    } catch (const std::exception& e) {
      failed = true;
      std::cerr << "writer job failed: " << e.what() << '\n';
    } catch (...) {
      failed = true;
      std::cerr << "writer job failed: unknown exception\n";
    }
    {
      std::lock_guard<std::mutex> lock(mu_);
      if (failed) ++failures_;
      --pending_;
      has_room_.notify_one();
      if (pending_ == 0) empty_.notify_all();
    }
  }
}

}  // namespace pt
