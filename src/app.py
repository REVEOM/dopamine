"""
Main Application Logic
Coordinates Tray, OSD, Settings, and Inhibitor.
"""

from PyQt6.QtCore import QObject, QTimer
from PyQt6.QtGui import QIcon, QGuiApplication
import sys
import os
import subprocess
import logging

from src.settings import Settings
from src.inhibitor import Inhibitor
from src.tray import TrayIcon
from src.osd import OSDWidget
from src.settings_dialog import SettingsDialog

logger = logging.getLogger(__name__)

class DopamineApp(QObject):
    def __init__(self, qapp):
        super().__init__()
        self.qapp = qapp
        
        # Core components
        self.settings = Settings()
        self.inhibitor = Inhibitor()
        
        # Load standard icons or assets (fallback to standard system icons if assets not present)
        # Using SVG icons from assets
        assets_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
        self.icon_active = QIcon(os.path.join(assets_dir, "icon_active.svg"))
        self.icon_inactive = QIcon(os.path.join(assets_dir, "icon_inactive.svg"))
        
        # Fallback if assets don't exist
        if self.icon_active.isNull():
            self.icon_active = QIcon.fromTheme("video-display", QIcon.fromTheme("computer"))
        if self.icon_inactive.isNull():
            self.icon_inactive = QIcon.fromTheme("preferences-desktop-screensaver", QIcon.fromTheme("computer-fail"))
        
        # UI components
        self.tray = TrayIcon()
        self.tray.setIcon(self.icon_inactive)
        
        self.osd = OSDWidget()
        
        # Setup connections
        self.tray.toggle_requested.connect(self.toggle)
        self.tray.settings_requested.connect(self.show_settings)
        self.tray.quit_requested.connect(self.quit_app)
        
        # Timer
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.on_timer_expire)
        
        # Initial State
        self.tray.show()
        
        if self.settings.get("start_active"):
            self.set_active(True)
        else:
            # Let the user know the app successfully started in background
            self._show_osd("Dopamine Started", False)
            
        # Optional: command line support for "--toggle" if single instance exists
        if "--toggle" in sys.argv:
            self.toggle()
            # If we want a pure CLI trigger, we could use DBus to communicate with the running instance.
            # For simplicity, we just toggle state of this instance.
            
    def toggle(self):
        self.set_active(not self.inhibitor.is_active)
        
    def set_active(self, active: bool):
        if active:
            success = self.inhibitor.inhibit()
            if success:
                self.tray.setIcon(self.icon_active)
                self.tray.set_active(True)
                self._show_osd("Sleep Inhibited", True)
                
                # Start Timer if enabled
                if self.settings.get("timer_enabled"):
                    duration = self.settings.get("timer_duration") * 60 * 1000 # convert to ms
                    self.timer.start(duration)
            else:
                self._show_osd("Error: Could not inhibit sleep!", False)
        else:
            self.inhibitor.uninhibit()
            self.tray.setIcon(self.icon_inactive)
            self.tray.set_active(False)
            self._show_osd("Normal Mode (Sleep Active)", False)
            self.timer.stop()
            
    def on_timer_expire(self):
        # Timer finished, turn off inhibitor
        self.set_active(False)
        self._show_osd("Timer Expired", False)
        
    def _show_osd(self, text: str, active: bool):
        if self.settings.get("osd_enabled"):
            pos = self.settings.get("osd_position", "bottom-center")
            self.osd.show_osd(text, active, position=pos)
            
    def show_settings(self):
        dialog = SettingsDialog(self.settings)
        dialog.exec()
        
    def quit_app(self):
        self.inhibitor.uninhibit()
        self.qapp.quit()
