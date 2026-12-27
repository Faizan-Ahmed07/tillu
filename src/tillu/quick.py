"""Requests that need no model. Only whole-sentence matches, so anything longer still goes to it."""

from __future__ import annotations

import re

from .actions import Action
from .keys import parse_combo

_COMBOS = {
    "new tab": "cmd+t", "open a new tab": "cmd+t", "close tab": "cmd+w", "close this tab": "cmd+w",
    "next tab": "ctrl+tab", "previous tab": "ctrl+shift+tab", "reopen tab": "cmd+shift+t", "new window": "cmd+n",
    "go back": "cmd+[", "go forward": "cmd+]", "refresh": "cmd+r", "reload": "cmd+r", "undo": "cmd+z",
    "undo that": "cmd+z", "redo": "cmd+shift+z", "copy": "cmd+c", "copy that": "cmd+c", "paste": "cmd+v",
    "select all": "cmd+a", "save": "cmd+s", "find": "cmd+f", "zoom in": "cmd+=", "zoom out": "cmd+-",
    "close window": "cmd+w", "close the window": "cmd+w", "close this window": "cmd+w", "close it": "cmd+w",
    "close all windows": "cmd+alt+w", "full screen": "ctrl+cmd+f", "hide this app": "cmd+h",
    "press enter": "enter", "press return": "enter", "press escape": "esc", "minimise": "cmd+m", "minimize": "cmd+m",
}
_NOT_APPS = re.compile(r"\b(and|then|tabs?|windows?|files?|folders?|menu|link|page|this|that|it|all|everything|document"
                       r"|note|popup|pop-up|dialog|sidebar)\b")
_POLITE = re.compile(r"^(?:(?:ok|okay|hey|please|can you|could you)[ ,]+)+|[ ,]+please$")
_GUIDE = re.compile(r"^(?:show me|where(?:'s| is| are| do| can)|point (?:to|at|out)|how (?:do|can|would) i"
                    r"|what(?:'s| is| does)|explain|which|why)\b")
STOP = {"stop", "cancel", "never mind", "nevermind", "stop it"}
CONTINUE = {"continue", "keep going", "carry on", "go on", "resume"}


def normalise(text: str) -> str:
    t = re.sub(r"\s+", " ", text.lower().replace("’", "'")).strip(" .!?,")
    return _POLITE.sub("", t).strip(" .!?,")


def is_guide(text: str) -> bool:
    """A question about the screen is answered by pointing, never by acting."""
    return bool(_GUIDE.match(normalise(text)))


def match(text: str) -> Action | None:
    t = normalise(text)
    if t in _COMBOS:
        return Action("press", keys=tuple(parse_combo(_COMBOS[t])))
    if m := re.fullmatch(r"scroll (up|down|left|right)", t):
        return Action("scroll", x=500, y=500, direction=m[1])
    if m := re.fullmatch(r"(?:go to|open|visit) ((?:https?://)?[a-z0-9-]+(?:\.[a-z0-9-]+)+(?:/\S*)?)", t):
        at = text.lower().find(m[1])  # paths can depend on capitals, which `normalise` drops
        said = text[at:at + len(m[1])] if at >= 0 else m[1]
        url = said if "://" in said else "https://" + said
        return Action("open_url", text=url)
    # One or two words only: "open safari", not "open the settings page and turn on dark mode".
    if m := re.fullmatch(r"(?:open|launch|switch to) ((?!the |my |a )[\w.&+-]+(?: [\w.&+-]+)?)", t):
        if not _NOT_APPS.search(m[1]):
            return Action("open_app", text=m[1])
    if re.fullmatch(r"(?:quit|close|exit)(?: (?:this|the) app)?", t) and t != "close":
        return Action("quit_app")
    if m := re.fullmatch(r"(?:quit|close|exit|shut|shut down|close down) (?:the )?"
                         r"((?!my |a )[\w.&+-]+(?: [\w.&+-]+){0,2}?)(?: app)?", t):
        if not _NOT_APPS.search(m[1]):
            return Action("quit_app", text=m[1])
    return None
