"""Decisions made inside the event tap. Pure, so they can be tested without a keyboard."""

from __future__ import annotations

HOLD = 0.25  # shorter than this is a tap


class Hotkey:
    """Hold to talk, tap to type. `feed` says whether to swallow the event and what happened."""

    def __init__(self, keycode: int, flags: int, relevant: int):
        self.keycode, self.flags, self.relevant = keycode, flags, relevant
        self.down_at: float | None = None
        self.draining = False  # the modifier was let go first: eat the key until it comes up too

    def feed(self, kind: str, keycode: int, flags: int, now: float) -> tuple[bool, str | None]:
        ours = keycode == self.keycode and kind in ("down", "up")
        if self.draining and ours:
            self.draining = kind != "up"
            return True, None
        if self.down_at is None:
            if ours and kind == "down" and flags & self.relevant == self.flags:
                self.down_at = now
                return True, "press"
            return False, None
        if ours and kind == "down":
            return True, None  # auto-repeat
        let_go = kind == "flags" and flags & self.relevant != self.flags
        if ours or let_go:
            held, self.down_at, self.draining = now - self.down_at, None, let_go
            return ours, "tap" if held < HOLD else "release"
        return False, None


class Takeover:
    """True once the person clearly grabs the mouse or keyboard. A nudge of the desk is not enough."""

    def __init__(self, distance: float = 40, window: float = 0.5):
        self.distance, self.window = distance, window
        self.moves: list[tuple[float, float]] = []

    def feed(self, kind: str, moved: float, now: float) -> bool:
        if kind != "move":
            self.moves.clear()
            return True
        self.moves = [(t, d) for t, d in self.moves if now - t < self.window] + [(now, moved)]
        if sum(d for _, d in self.moves) >= self.distance:
            self.moves.clear()
            return True
        return False
