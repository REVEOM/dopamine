"""
System Tray Implementation
"""

from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtCore import pyqtSignal, QObject
import logging

logger = logging.getLogger(__name__)

class TrayIcon(QSystemTrayIcon):
    # Signals
    toggle_requested = pyqtSignal()
    settings_requested = pyqtSignal()
    quit_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.active = False
        
        # Setup Menu
        self.menu = QMenu()
        
        self.action_toggle = QAction("Aktifleştir", self.menu)
        self.action_toggle.triggered.connect(self.toggle_requested.emit)
        
        self.action_settings = QAction("Ayarlar...", self.menu)
        self.action_settings.triggered.connect(self.settings_requested.emit)
        
        self.action_quit = QAction("Çıkış", self.menu)
        self.action_quit.triggered.connect(self.quit_requested.emit)
        
        self.menu.addAction(self.action_toggle)
        self.menu.addSeparator()
        self.menu.addAction(self.action_settings)
        self.menu.addSeparator()
        self.menu.addAction(self.action_quit)
        
        self.setContextMenu(self.menu)
        
        # Left click toggle (if platform supports it)
        self.activated.connect(self.on_activated)
        
    def on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            # Left click
            self.toggle_requested.emit()
            
    def set_active(self, active: bool):
        self.active = active
        
        # Update Icon
        # Placeholder for real icons
        # self.setIcon(QIcon("assets/icon_active.png" if active else "assets/icon_inactive.png"))
        
        # Update tooltip
        status = "Aktif (Uyku Engellendi)" if active else "Pasif (Normal Mod)"
        self.setToolTip(f"Dopamine: {status}")
        
        # Update Menu text
        self.action_toggle.setText("Devre Dışı Bırak" if active else "Aktifleştir")
