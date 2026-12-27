"""Find an installed app from what someone said or a model wrote."""

from __future__ import annotations

import difflib
import re
from pathlib import Path

FOLDERS = ["/Applications", "/Applications/Utilities", "/System/Applications", "/System/Applications/Utilities",
           "~/Applications", "/System/Library/CoreServices/Applications"]
ALSO = {"chrome": "Google Chrome", "vs code": "Visual Studio Code", "vscode": "Visual Studio Code", "word": "Microsoft Word",
        "excel": "Microsoft Excel", "powerpoint": "Microsoft PowerPoint", "teams": "Microsoft Teams",
        "settings": "System Settings", "system preferences": "System Settings", "iterm": "iTerm", "zoom": "zoom.us",
        "facetime": "FaceTime", "outlook": "Microsoft Outlook", "edge": "Microsoft Edge", "browser": "Safari"}


def installed(folders: list[str] = FOLDERS) -> dict[str, Path]:
    apps: dict[str, Path] = {}
    for folder in folders:
        for path in sorted(Path(folder).expanduser().glob("*.app")):
            apps.setdefault(path.stem, path)
    finder = Path("/System/Library/CoreServices/Finder.app")
    if finder.exists():
        apps.setdefault("Finder", finder)
    return apps


def find(name: str, apps: dict[str, Path]) -> tuple[str, Path]:
    want = name.lower().strip().removesuffix(".app").removesuffix(" app")
    by_lower = {n.lower(): n for n in apps}
    for candidate in (want, ALSO.get(want, "").lower()):
        if candidate in by_lower:
            hit = by_lower[candidate]
            return hit, apps[hit]
    starts = [n for low, n in by_lower.items() if low.startswith(want + " ") or low.endswith(" " + want)]
    if len(starts) == 1:
        return starts[0], apps[starts[0]]
    close = difflib.get_close_matches(want, by_lower, n=3, cutoff=0.8)
    if close:
        return by_lower[close[0]], apps[by_lower[close[0]]]
    raise LookupError(f"no app called “{name}” is installed")


def meant(request: str, apps: dict[str, Path]) -> str | None:
    """The app a request is to be done in: "change the title to Today in Obsidian" is for Obsidian.

    Only at the end of a phrase, because app names are ordinary words too: "in notes 3 to 5" is not about Notes.
    """
    names = {n.lower(): n for n in apps} | {short: full for short, full in ALSO.items() if full in apps}
    found = None
    for low, name in names.items():
        m = re.search(rf"\b(?:in|on|using|inside) (?:the |my )?{re.escape(low)}(?: app)?"
                      r"(?= *(?:$|[,.;!?]|\band\b|\bthen\b))", request, re.I)
        if m and (found is None or len(low) > len(found[0])):
            found = low, name
    return found[1] if found else None


def was_named(app: str, request: str) -> bool:
    """Did the user say this app's name? "chrome" is enough for Google Chrome, "google" is not."""
    said = request.lower()
    names = [app.lower(), *(short for short, full in ALSO.items() if full.lower() == app.lower())]
    names += [w for w in app.lower().split() if len(w) > 3 and w not in {"google", "microsoft", "adobe", "apple", "system"}]
    return any(re.search(rf"\b{re.escape(n)}\b", said) for n in names if n)
