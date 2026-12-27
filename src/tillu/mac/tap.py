"""One event tap for the talk key, Escape, and noticing that you have taken over."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable

import Quartz as Q

from ..gestures import Hotkey, Takeover
from ..keys import CODES, MODIFIERS, parse_combo
from .events import _FLAGS, TAG

ESC = CODES["esc"]
_KINDS = {
    Q.kCGEventKeyDown: "down", Q.kCGEventKeyUp: "up", Q.kCGEventFlagsChanged: "flags", Q.kCGEventMouseMoved: "move",
    Q.kCGEventLeftMouseDown: "click", Q.kCGEventRightMouseDown: "click", Q.kCGEventScrollWheel: "wheel",
}


class EventTap:
    def __init__(self, hotkey: str, on_hotkey: Callable[[str], None], on_escape: Callable[[], bool],
                 on_takeover: Callable[[], None], watching: Callable[[str], bool]):
        keys = parse_combo(hotkey)
        mods = [k for k in keys if k in MODIFIERS]
        if len(mods) == len(keys):
            raise ValueError("the hotkey needs a key as well as modifiers, such as ctrl+space")
        wanted = sum(_FLAGS[m] for m in mods)
        self.hotkey = Hotkey(CODES[keys[-1]], wanted, sum(_FLAGS.values()))
        self.takeover = Takeover()
        self.on_hotkey, self.on_escape, self.on_takeover, self.watching = on_hotkey, on_escape, on_takeover, watching
        self._tap = None
        self._ready = threading.Event()

    def start(self) -> bool:
        """False when macOS refuses, which means Accessibility is not granted yet."""
        threading.Thread(target=self._run, name="event-tap", daemon=True).start()
        self._ready.wait(3)
        return self._tap is not None

    def _run(self) -> None:
        mask = 0
        for kind in _KINDS:
            mask |= Q.CGEventMaskBit(kind)
        self._tap = Q.CGEventTapCreate(Q.kCGSessionEventTap, Q.kCGHeadInsertEventTap, Q.kCGEventTapOptionDefault,
                                       mask, self._event, None)
        self._ready.set()
        if self._tap is None:
            return
        source = Q.CFMachPortCreateRunLoopSource(None, self._tap, 0)
        Q.CFRunLoopAddSource(Q.CFRunLoopGetCurrent(), source, Q.kCFRunLoopCommonModes)
        Q.CGEventTapEnable(self._tap, True)
        Q.CFRunLoopRun()

    def _event(self, _proxy, etype, event, _refcon):
        if etype in (Q.kCGEventTapDisabledByTimeout, Q.kCGEventTapDisabledByUserInput):
            Q.CGEventTapEnable(self._tap, True)
            return event
        try:
            return None if self._handle(etype, event) else event
        except Exception:  # an error here must never freeze the keyboard
            return event

    def _handle(self, etype, event) -> bool:
        kind = _KINDS.get(etype)
        if kind is None or Q.CGEventGetIntegerValueField(event, Q.kCGEventSourceUserData) == TAG:
            return False
        now = time.monotonic()
        if kind in ("down", "up", "flags"):
            code = Q.CGEventGetIntegerValueField(event, Q.kCGKeyboardEventKeycode)
            swallow, what = self.hotkey.feed(kind, code, Q.CGEventGetFlags(event), now)
            if what:
                self.on_hotkey(what)
            if swallow or what:
                return swallow
            if kind == "down" and code == ESC and self.on_escape():
                return True
            if kind != "down":
                return False
        if self.watching(kind):
            moved = 0.0
            if kind == "move":
                moved = (abs(Q.CGEventGetIntegerValueField(event, Q.kCGMouseEventDeltaX))
                         + abs(Q.CGEventGetIntegerValueField(event, Q.kCGMouseEventDeltaY)))
            if self.takeover.feed(kind, moved, now):
                self.on_takeover()
        return False
