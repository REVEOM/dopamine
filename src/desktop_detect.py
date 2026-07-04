"""
Desktop Environment & Session Detection
Supports KDE Plasma, GNOME, XFCE, MATE, Cinnamon, Budgie, i3, Sway and more.
"""

import os
import subprocess
import logging

logger = logging.getLogger(__name__)


class DesktopEnvironment:
    UNKNOWN = "unknown"
    KDE = "kde"
    GNOME = "gnome"
    XFCE = "xfce"
    MATE = "mate"
    CINNAMON = "cinnamon"
    BUDGIE = "budgie"
    I3 = "i3"
    SWAY = "sway"
    LXDE = "lxde"
    LXQT = "lxqt"

    @staticmethod
    def detect() -> str:
        desktop = os.environ.get("XDG_CURRENT_DESKTOP", "").lower()
        session = os.environ.get("DESKTOP_SESSION", "").lower()
        gdm_session = os.environ.get("GDMSESSION", "").lower()

        if any(k in desktop for k in ("kde", "plasma")):
            return DesktopEnvironment.KDE
        if "gnome" in desktop or "gnome" in gdm_session:
            return DesktopEnvironment.GNOME
        if "xfce" in desktop or "xfce" in session:
            return DesktopEnvironment.XFCE
        if "mate" in desktop or "mate" in session:
            return DesktopEnvironment.MATE
        if "cinnamon" in desktop or "cinnamon" in session:
            return DesktopEnvironment.CINNAMON
        if "budgie" in desktop:
            return DesktopEnvironment.BUDGIE
        if "lxqt" in desktop or "lxqt" in session:
            return DesktopEnvironment.LXQT
        if "lxde" in desktop or "lxde" in session:
            return DesktopEnvironment.LXDE
        if "i3" in session or "i3" in desktop:
            return DesktopEnvironment.I3
        if "sway" in session or "sway" in desktop:
            return DesktopEnvironment.SWAY

        return DesktopEnvironment.UNKNOWN

    @staticmethod
    def is_wayland() -> bool:
        return (
            bool(os.environ.get("WAYLAND_DISPLAY"))
            or os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland"
        )

    @staticmethod
    def is_x11() -> bool:
        return bool(os.environ.get("DISPLAY")) and not DesktopEnvironment.is_wayland()

    @staticmethod
    def display_server() -> str:
        if DesktopEnvironment.is_wayland():
            return "Wayland"
        if DesktopEnvironment.is_x11():
            return "X11"
        return "Unknown"

    @staticmethod
    def info() -> dict:
        de = DesktopEnvironment.detect()
        return {
            "desktop": de,
            "display_server": DesktopEnvironment.display_server(),
            "wayland": DesktopEnvironment.is_wayland(),
            "x11": DesktopEnvironment.is_x11(),
            "xdg_desktop": os.environ.get("XDG_CURRENT_DESKTOP", "N/A"),
            "session": os.environ.get("DESKTOP_SESSION", "N/A"),
        }

    @staticmethod
    def pretty_name() -> str:
        de = DesktopEnvironment.detect()
        names = {
            DesktopEnvironment.KDE: "KDE Plasma",
            DesktopEnvironment.GNOME: "GNOME",
            DesktopEnvironment.XFCE: "XFCE",
            DesktopEnvironment.MATE: "MATE",
            DesktopEnvironment.CINNAMON: "Cinnamon",
            DesktopEnvironment.BUDGIE: "Budgie",
            DesktopEnvironment.I3: "i3",
            DesktopEnvironment.SWAY: "Sway",
            DesktopEnvironment.LXDE: "LXDE",
            DesktopEnvironment.LXQT: "LXQt",
        }
        return names.get(de, "Bilinmeyen Masaüstü")
