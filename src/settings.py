"""
Settings Manager — JSON backed, stored at ~/.config/dopamine/settings.json
"""

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_SETTINGS: dict = {
    # Core behaviour
    "inhibit_idle": True,
    "inhibit_sleep": True,
    # Timer
    "timer_enabled": False,
    "timer_duration": 60,       # minutes
    # Global hotkey
    "hotkey": "ctrl+shift+d",
    # Startup
    "autostart": False,
    "start_active": False,
    # Notifications
    "notifications": True,
    "osd_enabled": True,
    "osd_position": "bottom-center",   # bottom-center | bottom-left | bottom-right | top-center
    # Process watcher
    "process_watcher_enabled": False,
    "watched_processes": ["vlc", "mpv", "mplayer", "ffplay"],
    # Power
    "battery_check_enabled": False,
    "battery_threshold": 20,    # percent
}


class Settings:
    def __init__(self):
        self.config_dir = Path.home() / ".config" / "dopamine"
        self.config_file = self.config_dir / "settings.json"
        self._data: dict = {}
        self.load()

    # ------------------------------------------------------------------ #
    #  Load / Save                                                         #
    # ------------------------------------------------------------------ #

    def load(self) -> None:
        self.config_dir.mkdir(parents=True, exist_ok=True)
        if self.config_file.exists():
            try:
                with open(self.config_file, encoding="utf-8") as f:
                    self._data = json.load(f)
                logger.debug(f"Settings loaded from {self.config_file}")
            except Exception as exc:
                logger.warning(f"Could not load settings: {exc} — using defaults")
                self._data = {}

        # Fill missing keys with defaults
        for key, value in DEFAULT_SETTINGS.items():
            if key not in self._data:
                self._data[key] = value

    def save(self) -> None:
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
        except Exception as exc:
            logger.error(f"Could not save settings: {exc}")

    # ------------------------------------------------------------------ #
    #  Access                                                              #
    # ------------------------------------------------------------------ #

    def get(self, key: str, default=None):
        if default is None:
            default = DEFAULT_SETTINGS.get(key)
        return self._data.get(key, default)

    def set(self, key: str, value) -> None:
        self._data[key] = value
        self.save()

    def reset_all(self) -> None:
        self._data = dict(DEFAULT_SETTINGS)
        self.save()

    # Convenient dict-like access
    def __getitem__(self, key):
        return self.get(key)

    def __setitem__(self, key, value):
        self.set(key, value)

    def __contains__(self, key):
        return key in self._data
