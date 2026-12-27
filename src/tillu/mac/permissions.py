from __future__ import annotations

import platform

import Quartz

from . import ax


def accessibility_name() -> str:
    """macOS 27 renamed the page that holds this switch, twice."""
    version = tuple(int(p) for p in platform.mac_ver()[0].split(".")[:2])
    if version >= (27, 3):
        return "System & App Protection Override (only for Tillu, not “Bypass System Protections”)"
    return "Device Control and Data Access" if version >= (27, 0) else "Accessibility"


def missing(prompt: bool = False) -> list[str]:
    out = []
    if not Quartz.CGPreflightScreenCaptureAccess():
        out.append("Screen & System Audio Recording")
        if prompt:
            Quartz.CGRequestScreenCaptureAccess()
    if not ax.trusted(prompt):
        out.append(accessibility_name())
    return out
