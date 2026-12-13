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
  src/writer_queue.cpp
  src/dng_writer.cpp
  src/led_logic.cpp
  src/press_queue.cpp
  src/preview_layout.cpp
)
find_package(Threads REQUIRED)
find_package(PkgConfig REQUIRED)
pkg_check_modules(TIFF REQUIRED IMPORTED_TARGET libtiff-4)
target_link_libraries(pt_core PUBLIC Threads::Threads PkgConfig::TIFF)
target_include_directories(pt_core PUBLIC src)

if(NOT PT_HOST_ONLY)
  pkg_check_modules(LIBCAMERA REQUIRED IMPORTED_TARGET libcamera)
  pkg_check_modules(GPIOD REQUIRED IMPORTED_TARGET libgpiod>=2)
  pkg_check_modules(DRM REQUIRED IMPORTED_TARGET libdrm)
  add_executable(picturetime src/main.cpp src/hw/capture.cpp src/hw/gpio.cpp src/hw/drm_preview.cpp)
  target_link_libraries(picturetime PRIVATE pt_core PkgConfig::LIBCAMERA PkgConfig::GPIOD PkgConfig::DRM)
  install(TARGETS picturetime RUNTIME DESTINATION bin)
endif()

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
    tests/writer_queue_test.cpp
    tests/dng_writer_test.cpp
    tests/led_logic_test.cpp
    tests/press_queue_test.cpp
    tests/preview_layout_test.cpp
  )
  target_compile_definitions(pt_tests PRIVATE
    PT_CHECK_DNG_SCRIPT="${CMAKE_CURRENT_SOURCE_DIR}/../../tools/check_dng.py")
  target_link_libraries(pt_tests PRIVATE pt_core GTest::gtest_main)
  include(GoogleTest)
  gtest_discover_tests(pt_tests)
endif()
