"""
Universal Screen & Sleep Inhibitor
Tries 7 different methods in order — works on KDE, GNOME, XFCE, Wayland, X11, etc.

Priority chain:
  1. org.freedesktop.login1 (D-Bus system)  — best, Wayland+X11
  2. org.freedesktop.ScreenSaver (D-Bus)    — screensaver only
  3. org.gnome.SessionManager (D-Bus)       — GNOME specific
  4. systemd-inhibit (CLI)                  — all systemd distros
  5. xdg-screensaver (CLI)                  — X11 DEs
  6. xset (CLI)                             — X11 fallback
  7. xdotool keepalive (simulated input)    — last resort
"""

import os
import subprocess
import logging
import threading
from typing import Optional

logger = logging.getLogger(__name__)


class Inhibitor:
    def __init__(self):
        self._active: bool = False
        self._method: Optional[str] = None

        # Method-specific state
        self._inhibit_fd: Optional[int] = None          # login1 file descriptor
        self._inhibit_cookie: Optional[int] = None      # ScreenSaver / GNOME cookie
        self._inhibit_process: Optional[subprocess.Popen] = None  # systemd-inhibit proc
        self._screensaver_service: Optional[str] = None
        self._keepalive_thread: Optional[threading.Thread] = None
        self._stop_keepalive = threading.Event()

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def inhibit(self) -> bool:
        """Try each method in priority order. Returns True if any succeeded."""
        if self._active:
            return True

        chain = [
            ("login1",         self._inhibit_login1),
            ("screensaver",    self._inhibit_screensaver),
            ("gnome-session",  self._inhibit_gnome_session),
            ("systemd-inhibit",self._inhibit_systemd_inhibit),
            ("xdg-screensaver",self._inhibit_xdg_screensaver),
            ("xset",           self._inhibit_xset),
            ("xdotool",        self._inhibit_xdotool),
        ]

        for name, fn in chain:
            try:
                if fn():
                    self._active = True
                    logger.info(f"Inhibit active via: {self._method}")
                    return True
            except Exception as exc:
                logger.debug(f"[{name}] failed: {exc}")

        logger.error("All inhibit methods failed!")
        return False

    def uninhibit(self) -> None:
        """Release the active inhibit."""
        if not self._active:
            return

        self._stop_keepalive.set()   # Signal keepalive thread to stop

        try:
            if self._method == "login1":
                if self._inhibit_fd is not None:
                    os.close(self._inhibit_fd)
                    self._inhibit_fd = None

            elif self._method == "screensaver":
                self._screensaver_uninhibit()

            elif self._method == "gnome-session":
                self._gnome_uninhibit()

            elif self._method == "systemd-inhibit":
                if self._inhibit_process and self._inhibit_process.poll() is None:
                    self._inhibit_process.terminate()
                    self._inhibit_process.wait(timeout=3)
                self._inhibit_process = None

            elif self._method == "xdg-screensaver":
                subprocess.run(["xdg-screensaver", "resume", "0"],
                               capture_output=True, timeout=5)

            elif self._method == "xset":
                subprocess.run(["xset", "s", "on"], capture_output=True)
                subprocess.run(["xset", "+dpms"], capture_output=True)

            # xdotool: keepalive thread already stopped above

        except Exception as exc:
            logger.error(f"Error releasing inhibit ({self._method}): {exc}")

        self._active = False
        self._method = None
        self._inhibit_fd = None
        self._inhibit_cookie = None
        self._inhibit_process = None
        self._stop_keepalive.clear()

    # ------------------------------------------------------------------ #
    #  Properties                                                          #
    # ------------------------------------------------------------------ #

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def method(self) -> Optional[str]:
        return self._method

    @property
    def method_display(self) -> str:
        """Human-readable method name for the UI."""
        names = {
            "login1":          "D-Bus login1",
            "screensaver":     "D-Bus ScreenSaver",
            "gnome-session":   "GNOME Session",
            "systemd-inhibit": "systemd-inhibit",
            "xdg-screensaver": "xdg-screensaver",
            "xset":            "xset",
            "xdotool":         "xdotool (simülasyon)",
        }
        return names.get(self._method or "", "—")

    # ------------------------------------------------------------------ #
    #  Method 1: org.freedesktop.login1 (D-Bus System Bus)                #
    #  Works: KDE, GNOME, XFCE, MATE, Cinnamon — Wayland + X11           #
    # ------------------------------------------------------------------ #

    def _inhibit_login1(self) -> bool:
        import dbus  # type: ignore
        bus = dbus.SystemBus()
        login1 = bus.get_object("org.freedesktop.login1", "/org/freedesktop/login1")
        manager = dbus.Interface(login1, "org.freedesktop.login1.Manager")
        fd = manager.Inhibit(
            "idle:sleep:handle-lid-switch",
            "Dopamine",
            "Kullanıcı ekranı açık tutmak istiyor",
            "block",
        )
        self._inhibit_fd = fd.take()
        self._method = "login1"
        return True

    # ------------------------------------------------------------------ #
    #  Method 2: org.freedesktop.ScreenSaver (D-Bus Session Bus)          #
    #  Works: KDE, GNOME, XFCE, etc.                                      #
    # ------------------------------------------------------------------ #

    def _inhibit_screensaver(self) -> bool:
        import dbus  # type: ignore
        bus = dbus.SessionBus()

        # Try standard freedesktop first, then KDE's own service
        services = [
            ("org.freedesktop.ScreenSaver", "/org/freedesktop/ScreenSaver",
             "org.freedesktop.ScreenSaver"),
            ("org.kde.screensaver",          "/ScreenSaver",
             "org.freedesktop.ScreenSaver"),
        ]

        for svc, path, iface in services:
            try:
                obj = bus.get_object(svc, path)
                ss = dbus.Interface(obj, iface)
                cookie = ss.Inhibit("Dopamine", "Kullanıcı isteği")
                self._inhibit_cookie = int(cookie)
                self._screensaver_service = svc
                self._method = "screensaver"
                return True
            except Exception:
                continue
        return False

    def _screensaver_uninhibit(self) -> None:
        try:
            import dbus  # type: ignore
            bus = dbus.SessionBus()
            svc = self._screensaver_service or "org.freedesktop.ScreenSaver"
            path = "/ScreenSaver" if "kde" in svc else "/org/freedesktop/ScreenSaver"
            obj = bus.get_object(svc, path)
            ss = dbus.Interface(obj, "org.freedesktop.ScreenSaver")
            ss.UnInhibit(dbus.UInt32(self._inhibit_cookie))
        except Exception as exc:
            logger.debug(f"ScreenSaver uninhibit failed: {exc}")

    # ------------------------------------------------------------------ #
    #  Method 3: org.gnome.SessionManager (D-Bus)                         #
    #  Works: GNOME 3 / GNOME 40+                                         #
    # ------------------------------------------------------------------ #

    def _inhibit_gnome_session(self) -> bool:
        import dbus  # type: ignore
        bus = dbus.SessionBus()
        sm = bus.get_object("org.gnome.SessionManager", "/org/gnome/SessionManager")
        iface = dbus.Interface(sm, "org.gnome.SessionManager")
        # Flags: 4 = inhibit idle, 8 = inhibit suspend  (4|8 = 12)
        cookie = iface.Inhibit(
            "Dopamine",
            dbus.UInt32(0),
            "Kullanıcı isteği",
            dbus.UInt32(12),
        )
        self._inhibit_cookie = int(cookie)
        self._method = "gnome-session"
        return True

    def _gnome_uninhibit(self) -> None:
        try:
            import dbus  # type: ignore
            bus = dbus.SessionBus()
            obj = bus.get_object("org.gnome.SessionManager", "/org/gnome/SessionManager")
            iface = dbus.Interface(obj, "org.gnome.SessionManager")
            iface.Uninhibit(dbus.UInt32(self._inhibit_cookie))
        except Exception as exc:
            logger.debug(f"GNOME session uninhibit failed: {exc}")

    # ------------------------------------------------------------------ #
    #  Method 4: systemd-inhibit CLI                                       #
    #  Works: All systemd-based distros                                    #
    # ------------------------------------------------------------------ #

    def _inhibit_systemd_inhibit(self) -> bool:
        proc = subprocess.Popen(
            [
                "systemd-inhibit",
                "--what=idle:sleep:handle-lid-switch",
                "--who=Dopamine",
                "--why=Kullanıcı isteği",
                "--mode=block",
                "sleep", "infinity",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        import time; time.sleep(0.15)
        if proc.poll() is None:  # Still running → success
            self._inhibit_process = proc
            self._method = "systemd-inhibit"
            return True
        return False

    # ------------------------------------------------------------------ #
    #  Method 5: xdg-screensaver                                          #
    #  Works: X11 DEs                                                     #
    # ------------------------------------------------------------------ #

    def _inhibit_xdg_screensaver(self) -> bool:
        r = subprocess.run(
            ["xdg-screensaver", "suspend", "0"],
            capture_output=True, timeout=5,
        )
        if r.returncode == 0:
            self._method = "xdg-screensaver"
            return True
        return False

    # ------------------------------------------------------------------ #
    #  Method 6: xset                                                     #
    #  Works: X11 only                                                    #
    # ------------------------------------------------------------------ #

    def _inhibit_xset(self) -> bool:
        r1 = subprocess.run(["xset", "s", "off"], capture_output=True)
        r2 = subprocess.run(["xset", "-dpms"], capture_output=True)
        if r1.returncode == 0:
            self._method = "xset"
            self._start_keepalive()
            return True
        return False

    # ------------------------------------------------------------------ #
    #  Method 7: xdotool simulated input (last resort)                    #
    #  Works: Everywhere with xdotool installed                           #
    # ------------------------------------------------------------------ #

    def _inhibit_xdotool(self) -> bool:
        # Verify xdotool is available
        r = subprocess.run(["which", "xdotool"], capture_output=True)
        if r.returncode != 0:
            return False
        self._method = "xdotool"
        self._start_keepalive()
        return True

    # ------------------------------------------------------------------ #
    #  Keep-alive thread (for xset / xdotool methods)                     #
    # ------------------------------------------------------------------ #

    def _start_keepalive(self) -> None:
        self._stop_keepalive.clear()
        self._keepalive_thread = threading.Thread(
            target=self._keepalive_loop, daemon=True
        )
        self._keepalive_thread.start()

    def _keepalive_loop(self) -> None:
        """Send a harmless keypress every 30 s to prevent screensaver."""
        while not self._stop_keepalive.wait(timeout=30):
            if self._method == "xdotool":
                try:
                    subprocess.run(
                        ["xdotool", "key", "shift"],
                        capture_output=True, timeout=2,
                    )
                except Exception:
                    pass
            # For xset the settings persist, no action needed
