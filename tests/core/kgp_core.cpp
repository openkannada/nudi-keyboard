// Types key sequences through Keyman Core, the engine of Keyman for Windows, macOS and Linux.
// Usage: kgp_core keyboard.kmx < sequences.txt
// Each input line is a sequence of US-layout characters; [MODS K_NAME] types one virtual key.
// Each output line is the resulting text, UTF-8.

#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <string>
#include <vector>

#include <keyman/keyman_core_api.h>

namespace {

struct Key {
  uint16_t vk;
  uint16_t mods;
  char32_t passthrough;
};

const std::map<std::string, uint16_t> kNamedKeys = {
  {"K_SPACE", 0x20}, {"K_BKSP", 0x08}, {"K_ENTER", 0x0D}, {"K_PERIOD", 0xBE},
  {"K_COMMA", 0xBC}, {"K_SLASH", 0xBF}, {"K_BKSLASH", 0xDC}, {"K_COLON", 0xBA},
  {"K_QUOTE", 0xDE}, {"K_LBRKT", 0xDB}, {"K_RBRKT", 0xDD}, {"K_HYPHEN", 0xBD},
  {"K_EQUAL", 0xBB}, {"K_BKQUOTE", 0xC0},
};

// US layout: character -> (virtual key, shifted)
const std::map<char, std::pair<uint16_t, bool>> kPunct = {
  {' ', {0x20, false}}, {'.', {0xBE, false}}, {'>', {0xBE, true}}, {',', {0xBC, false}},
  {'<', {0xBC, true}}, {'/', {0xBF, false}}, {'?', {0xBF, true}}, {'\\', {0xDC, false}},
  {'|', {0xDC, true}}, {';', {0xBA, false}}, {':', {0xBA, true}}, {'\'', {0xDE, false}},
  {'"', {0xDE, true}}, {'-', {0xBD, false}}, {'_', {0xBD, true}}, {'=', {0xBB, false}},
  {'+', {0xBB, true}}, {'`', {0xC0, false}}, {'~', {0xC0, true}}, {'!', {0x31, true}},
  {'@', {0x32, true}}, {'#', {0x33, true}}, {'$', {0x34, true}}, {'%', {0x35, true}},
  {'^', {0x36, true}}, {'&', {0x37, true}}, {'*', {0x38, true}}, {'(', {0x39, true}},
  {')', {0x30, true}},
};

bool parse(const std::string &line, std::vector<Key> &keys) {
  for (size_t i = 0; i < line.size(); i++) {
    char c = line[i];
    if (c == '[') {
      size_t end = line.find(']', i);
      if (end == std::string::npos) return false;
      std::string spec = line.substr(i + 1, end - i - 1);
      i = end;
      uint16_t mods = 0;
      size_t pos;
      while ((pos = spec.find(' ')) != std::string::npos) {
        std::string m = spec.substr(0, pos);
        spec = spec.substr(pos + 1);
        if (m == "SHIFT") mods |= KM_CORE_MODIFIER_SHIFT;
        else if (m == "RALT") mods |= KM_CORE_MODIFIER_RALT;
        else return false;
      }
      uint16_t vk;
      if (spec.size() == 3 && spec.rfind("K_", 0) == 0) vk = static_cast<uint16_t>(spec[2]);
      else if (kNamedKeys.count(spec)) vk = kNamedKeys.at(spec);
      else return false;
      keys.push_back({vk, mods, 0});
    } else if (c >= 'a' && c <= 'z') {
      keys.push_back({static_cast<uint16_t>(c - 'a' + 'A'), 0, static_cast<char32_t>(c)});
    } else if (c >= 'A' && c <= 'Z') {
      keys.push_back({static_cast<uint16_t>(c), KM_CORE_MODIFIER_SHIFT, static_cast<char32_t>(c)});
    } else if (c >= '0' && c <= '9') {
      keys.push_back({static_cast<uint16_t>(c), 0, static_cast<char32_t>(c)});
    } else if (kPunct.count(c)) {
      auto [vk, shifted] = kPunct.at(c);
      keys.push_back({vk, static_cast<uint16_t>(shifted ? KM_CORE_MODIFIER_SHIFT : 0), static_cast<char32_t>(c)});
    } else {
      return false;
    }
  }
  return true;
}

std::u16string to_utf16(const std::u32string &s) {
  std::u16string out;
  for (char32_t c : s) {
    if (c >= 0x10000) {
      c -= 0x10000;
      out.push_back(static_cast<char16_t>(0xD800 + (c >> 10)));
      out.push_back(static_cast<char16_t>(0xDC00 + (c & 0x3FF)));
    } else {
      out.push_back(static_cast<char16_t>(c));
    }
  }
  return out;
}

std::string to_utf8(const std::u32string &s) {
  std::string out;
  for (char32_t c : s) {
    if (c < 0x80) out += static_cast<char>(c);
    else if (c < 0x800) { out += static_cast<char>(0xC0 | (c >> 6)); out += static_cast<char>(0x80 | (c & 0x3F)); }
    else if (c < 0x10000) { out += static_cast<char>(0xE0 | (c >> 12)); out += static_cast<char>(0x80 | ((c >> 6) & 0x3F)); out += static_cast<char>(0x80 | (c & 0x3F)); }
    else { out += static_cast<char>(0xF0 | (c >> 18)); out += static_cast<char>(0x80 | ((c >> 12) & 0x3F)); out += static_cast<char>(0x80 | ((c >> 6) & 0x3F)); out += static_cast<char>(0x80 | (c & 0x3F)); }
  }
  return out;
}

}  // namespace

int main(int argc, char *argv[]) {
  if (argc != 2) {
    std::cerr << "usage: kgp_core keyboard.kmx < sequences.txt\n";
    return 2;
  }
  std::ifstream file(argv[1], std::ios::binary);
  std::vector<char> blob((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
  km_core_keyboard *keyboard = nullptr;
  if (km_core_keyboard_load_from_blob(argv[1], blob.data(), blob.size(), &keyboard) != KM_CORE_STATUS_OK) {
    std::cerr << "cannot load " << argv[1] << "\n";
    return 1;
  }
  km_core_option_item env[] = {KM_CORE_OPTIONS_END};

  std::string line;
  int status = 0;
  while (std::getline(std::cin, line)) {
    std::vector<Key> keys;
    if (!parse(line, keys)) {
      std::cerr << "cannot parse: " << line << "\n";
      status = 1;
      std::cout << "\n";
      continue;
    }
    km_core_state *state = nullptr;
    km_core_state_create(keyboard, env, &state);
    std::u32string text;
    for (const Key &key : keys) {
      std::u16string context = to_utf16(text);
      km_core_state_context_set_if_needed(state, reinterpret_cast<const km_core_cu *>(context.c_str()));
      km_core_process_event(state, key.vk, key.mods, 1, KM_CORE_EVENT_FLAG_DEFAULT);
      const km_core_actions *a = km_core_state_get_actions(state);
      for (unsigned int i = 0; i < a->code_points_to_delete && !text.empty(); i++) text.pop_back();
      for (const km_core_usv *p = a->output; p && *p; p++) text.push_back(*p);
      if (a->emit_keystroke) {
        if (key.vk == 0x08) { if (!text.empty()) text.pop_back(); }
        else if (key.passthrough) text.push_back(key.passthrough);
      }
      km_core_process_event(state, key.vk, key.mods, 0, KM_CORE_EVENT_FLAG_DEFAULT);
    }
    std::cout << to_utf8(text) << "\n";
    km_core_state_dispose(state);
  }
  km_core_keyboard_dispose(keyboard);
  return status;
}
