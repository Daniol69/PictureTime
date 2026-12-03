cmake_minimum_required(VERSION 3.16)
project(picturetime CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
add_compile_options(-Wall -Wextra)

option(PT_HOST_ONLY "Build only the hardware-independent core and its tests" OFF)

add_library(pt_core STATIC
  src/settings.cpp
  src/exposure.cpp
  src/storage.cpp
  src/shot_log.cpp
)
target_include_directories(pt_core PUBLIC src)

if(PT_HOST_ONLY)
  # System GoogleTest (apt: libgtest-dev); fall back to downloading it.
  find_package(GTest QUIET)
  if(NOT GTest_FOUND)
    include(FetchContent)
    FetchContent_Declare(googletest
      URL https://github.com/google/googletest/archive/refs/tags/v1.15.2.tar.gz)
    FetchContent_MakeAvailable(googletest)
  endif()
  enable_testing()
  add_executable(pt_tests
    tests/settings_test.cpp
    tests/exposure_test.cpp
    tests/storage_test.cpp
    tests/shot_log_test.cpp
  )
  target_link_libraries(pt_tests PRIVATE pt_core GTest::gtest_main)
  include(GoogleTest)
  gtest_discover_tests(pt_tests)
endif()
