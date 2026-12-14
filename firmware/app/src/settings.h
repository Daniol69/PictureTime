#pragma once
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace pt {

enum class ColorMode { Color, BW };

// Continuous: the sensor streams full resolution all the time (instant shot, ~10 fps preview).
// Switch (test mode): fast reduced mode while framing, full resolution only for the shot.
enum class CaptureMode { Continuous, Switch };

// nullopt means "auto" for shutter_us and iso.
struct Settings {
  std::optional<int> shutter_us;
  std::optional<int> iso;
  ColorMode mode = ColorMode::Color;
  bool bw_push = true;
  // Live preview on a connected screen (HDMI today, the eyepiece micro-display later). "auto" = on.
  bool preview = true;
  CaptureMode capture = CaptureMode::Continuous;
};

struct ParseResult {
  Settings settings;
  std::vector<std::string> warnings;
};

// Parses "key = value" lines; '#' starts a comment. Unknown keys and invalid
// values produce a warning and keep the default.
ParseResult parse_settings(std::string_view text);

}  // namespace pt
