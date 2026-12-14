#include "settings.h"

#include <algorithm>
#include <cctype>
#include <string>

#include "exposure.h"

namespace pt {
namespace {

std::string_view trim(std::string_view s) {
  while (!s.empty() && std::isspace(static_cast<unsigned char>(s.front()))) s.remove_prefix(1);
  while (!s.empty() && std::isspace(static_cast<unsigned char>(s.back()))) s.remove_suffix(1);
  return s;
}

std::string lower(std::string_view s) {
  std::string out(s);
  std::transform(out.begin(), out.end(), out.begin(),
                 [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
  return out;
}

constexpr int kIsoDial[] = {100, 200, 400, 800, 1600, 3200, 6400};

}  // namespace

ParseResult parse_settings(std::string_view text) {
  ParseResult r;
  int line_no = 0;
  while (!text.empty()) {
    const size_t nl = text.find('\n');
    std::string_view line = text.substr(0, nl);
    text = (nl == std::string_view::npos) ? std::string_view{} : text.substr(nl + 1);
    ++line_no;

    if (const size_t hash = line.find('#'); hash != std::string_view::npos) line = line.substr(0, hash);
    line = trim(line);
    if (line.empty()) continue;

    const size_t eq = line.find('=');
    const std::string where = "line " + std::to_string(line_no) + ": ";
    if (eq == std::string_view::npos) {
      r.warnings.push_back(where + "expected key=value");
      continue;
    }
    const std::string key = lower(trim(line.substr(0, eq)));
    const std::string value = lower(trim(line.substr(eq + 1)));

    if (key == "shutter") {
      if (value == "auto") {
        r.settings.shutter_us.reset();
      } else if (auto us = parse_shutter(value)) {
        r.settings.shutter_us = *us;
      } else {
        r.warnings.push_back(where + "invalid shutter '" + value + "'");
      }
    } else if (key == "iso") {
      if (value == "auto") {
        r.settings.iso.reset();
      } else {
        bool ok = false;
        for (int iso : kIsoDial) {
          if (value == std::to_string(iso)) {
            r.settings.iso = iso;
            ok = true;
          }
        }
        if (!ok) r.warnings.push_back(where + "invalid iso '" + value + "'");
      }
    } else if (key == "mode") {
      if (value == "color") r.settings.mode = ColorMode::Color;
      else if (value == "bw") r.settings.mode = ColorMode::BW;
      else r.warnings.push_back(where + "invalid mode '" + value + "'");
    } else if (key == "bw_push") {
      if (value == "on") r.settings.bw_push = true;
      else if (value == "off") r.settings.bw_push = false;
      else r.warnings.push_back(where + "invalid bw_push '" + value + "'");
    } else if (key == "capture") {
      if (value == "continuous") r.settings.capture = CaptureMode::Continuous;
      else if (value == "switch") r.settings.capture = CaptureMode::Switch;
      else r.warnings.push_back(where + "invalid capture '" + value + "'");
    } else if (key == "preview") {
      if (value == "auto") r.settings.preview = true;
      else if (value == "off") r.settings.preview = false;
      else r.warnings.push_back(where + "invalid preview '" + value + "'");
    } else {
      r.warnings.push_back(where + "unknown key '" + key + "'");
    }
  }
  return r;
}

}  // namespace pt
