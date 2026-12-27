"""Key names a model may write, and their macOS virtual key codes (HIToolbox Events.h, ANSI)."""

MODIFIERS = {"cmd": 55, "shift": 56, "alt": 58, "ctrl": 59}
ALIASES = {
    "command": "cmd", "meta": "cmd", "super": "cmd", "option": "alt", "opt": "alt", "control": "ctrl",
    "return": "enter", "escape": "esc", "backspace": "delete", "del": "delete", "spacebar": "space",
    "arrowup": "up", "arrowdown": "down", "arrowleft": "left", "arrowright": "right",
    "page_up": "pageup", "page_down": "pagedown", "pgup": "pageup", "pgdn": "pagedown", "plus": "=", "minus": "-",
}
CODES = {
    **MODIFIERS,
    "a": 0, "s": 1, "d": 2, "f": 3, "h": 4, "g": 5, "z": 6, "x": 7, "c": 8, "v": 9, "b": 11, "q": 12, "w": 13,
    "e": 14, "r": 15, "y": 16, "t": 17, "1": 18, "2": 19, "3": 20, "4": 21, "6": 22, "5": 23, "=": 24, "9": 25,
    "7": 26, "-": 27, "8": 28, "0": 29, "]": 30, "o": 31, "u": 32, "[": 33, "i": 34, "p": 35, "enter": 36,
    "l": 37, "j": 38, "'": 39, "k": 40, ";": 41, "\\": 42, ",": 43, "/": 44, "n": 45, "m": 46, ".": 47,
    "tab": 48, "space": 49, "`": 50, "delete": 51, "esc": 53, "home": 115, "pageup": 116, "forwarddelete": 117,
    "end": 119, "pagedown": 121, "left": 123, "right": 124, "down": 125, "up": 126,
    "f1": 122, "f2": 120, "f3": 99, "f4": 118, "f5": 96, "f6": 97, "f7": 98, "f8": 100, "f9": 101, "f10": 109,
    "f11": 103, "f12": 111,
}


def parse_combo(combo: str) -> list[str]:
    """"Cmd+Shift+T" -> ["cmd", "shift", "t"]. Raises ValueError for anything not on the keyboard."""
    keys = []
    for part in combo.lower().replace(" ", "").replace("++", "+plus").split("+"):
        key = ALIASES.get(part, part)
        if key not in CODES:
            raise ValueError(f"unknown key {part!r}")
        keys.append(key)
    mains = [k for k in keys if k not in MODIFIERS]
    if len(mains) > 1:
        raise ValueError(f"press one key at a time, not {combo!r}")
    return [k for k in MODIFIERS if k in keys] + mains
