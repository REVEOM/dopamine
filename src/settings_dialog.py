"""
Settings Dialog UI
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, 
    QCheckBox, QSpinBox, QComboBox, QPushButton, QLabel, QGroupBox
)
from PyQt6.QtCore import Qt
import logging
from src.settings import Settings

logger = logging.getLogger(__name__)

class SettingsDialog(QDialog):
    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        
        self.setWindowTitle("Dopamine Settings")
        self.resize(400, 300)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)
        
        # Apply Modern Dark Theme
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #3a3a3a;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 15px;
                color: #f39c12;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
            QCheckBox {
                spacing: 8px;
                color: #dddddd;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid #555555;
                background-color: #2b2b2b;
            }
            QCheckBox::indicator:checked {
                background-color: #f39c12;
                border: 1px solid #f39c12;
            }
            QSpinBox, QComboBox {
                background-color: #2b2b2b;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px 8px;
                color: #ffffff;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #3a3a3a;
                border-radius: 2px;
            }
            QPushButton {
                background-color: #2b2b2b;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 6px 16px;
                color: #ffffff;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a3a3a;
                border: 1px solid #f39c12;
            }
            QPushButton:pressed {
                background-color: #f39c12;
                color: #000000;
            }
        """)
        
        # --- Core Options ---
        self.core_group = QGroupBox("Core Features")
        self.core_layout = QVBoxLayout(self.core_group)
        
        self.cb_inhibit_idle = QCheckBox("Prevent screen from turning off (Idle)")
        self.cb_inhibit_sleep = QCheckBox("Prevent system sleep/suspend")
        self.cb_autostart = QCheckBox("Start at login (Autostart)")
        self.cb_start_active = QCheckBox("Enable automatically on startup")
        
        self.core_layout.addWidget(self.cb_inhibit_idle)
        self.core_layout.addWidget(self.cb_inhibit_sleep)
        self.core_layout.addWidget(self.cb_autostart)
        self.core_layout.addWidget(self.cb_start_active)
        
        # --- UI Options ---
        self.ui_group = QGroupBox("Interface & Notifications")
        self.ui_layout = QFormLayout(self.ui_group)
        
        self.cb_osd_enabled = QCheckBox("Show On-Screen Display (OSD)")
        self.combo_osd_pos = QComboBox()
        self.combo_osd_pos.addItems([
            "bottom-center", "bottom-left", "bottom-right", "top-center"
        ])
        
        self.ui_layout.addRow(self.cb_osd_enabled)
        self.ui_layout.addRow("OSD Position:", self.combo_osd_pos)
        
        # --- Timer Options ---
        self.timer_group = QGroupBox("Timer")
        self.timer_layout = QHBoxLayout(self.timer_group)
        
        self.cb_timer_enabled = QCheckBox("Enable timer")
        self.spin_timer = QSpinBox()
        self.spin_timer.setRange(1, 1440) # up to 24 hours
        self.spin_timer.setSuffix(" minutes")
        
        self.timer_layout.addWidget(self.cb_timer_enabled)
        self.timer_layout.addWidget(self.spin_timer)
        self.timer_layout.addStretch()
        
        # Add groups to main layout
        self.layout.addWidget(self.core_group)
        self.layout.addWidget(self.ui_group)
        self.layout.addWidget(self.timer_group)
        self.layout.addStretch()
        
        # Buttons
        self.btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Save")
        self.btn_cancel = QPushButton("Cancel")
        
        self.btn_save.clicked.connect(self.save_and_close)
        self.btn_cancel.clicked.connect(self.reject)
        
        self.btn_layout.addStretch()
        self.btn_layout.addWidget(self.btn_cancel)
        self.btn_layout.addWidget(self.btn_save)
        
        self.layout.addLayout(self.btn_layout)
        
        self.load_settings()
        
    def load_settings(self):
        self.cb_inhibit_idle.setChecked(self.settings.get("inhibit_idle"))
        self.cb_inhibit_sleep.setChecked(self.settings.get("inhibit_sleep"))
        self.cb_autostart.setChecked(self.settings.get("autostart"))
        self.cb_start_active.setChecked(self.settings.get("start_active"))
        
        self.cb_osd_enabled.setChecked(self.settings.get("osd_enabled"))
        pos = self.settings.get("osd_position")
        idx = self.combo_osd_pos.findText(pos)
        if idx >= 0:
            self.combo_osd_pos.setCurrentIndex(idx)
            
        self.cb_timer_enabled.setChecked(self.settings.get("timer_enabled"))
        self.spin_timer.setValue(self.settings.get("timer_duration"))
        
    def save_and_close(self):
        self.settings.set("inhibit_idle", self.cb_inhibit_idle.isChecked())
        self.settings.set("inhibit_sleep", self.cb_inhibit_sleep.isChecked())
        
        autostart = self.cb_autostart.isChecked()
        self.settings.set("autostart", autostart)
        self.update_autostart(autostart)
        
        self.settings.set("start_active", self.cb_start_active.isChecked())
        
        self.settings.set("osd_enabled", self.cb_osd_enabled.isChecked())
        self.settings.set("osd_position", self.combo_osd_pos.currentText())
        
        self.settings.set("timer_enabled", self.cb_timer_enabled.isChecked())
        self.settings.set("timer_duration", self.spin_timer.value())
        
        self.accept()
        
    def update_autostart(self, enable: bool):
        # Auto-start logic will go here
        import os
        from pathlib import Path
        autostart_dir = Path.home() / ".config" / "autostart"
        desktop_file = autostart_dir / "dopamine.desktop"
        
        if enable:
            autostart_dir.mkdir(parents=True, exist_ok=True)
            icon_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'assets', 'icon_active.svg'))
            desktop_content = f"""[Desktop Entry]
Type=Application
Name=Dopamine
Comment=Universal Linux Screen & Sleep Inhibitor (Caffeine Alternative)
Exec={os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'dopamine.py'))}
Icon={icon_path}
Terminal=false
Categories=Utility;
"""
            try:
                with open(desktop_file, "w") as f:
                    f.write(desktop_content)
            except Exception as e:
                logger.error(f"Autostart enable failed: {e}")
        else:
            if desktop_file.exists():
                try:
                    desktop_file.unlink()
                except Exception as e:
                    logger.error(f"Autostart disable failed: {e}")
