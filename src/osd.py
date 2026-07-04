"""
On-Screen Display (OSD) Popup
Shows a frameless, transparent popup similar to volume/brightness indicators.
"""

from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath

class OSDWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # OSD Properties
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        
        # Layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Content Widget (for background styling and rounded corners)
        self.content_widget = QWidget(self)
        self.content_widget.setStyleSheet("""
            QWidget {
                background-color: rgba(30, 30, 30, 200);
                border-radius: 16px;
                color: white;
            }
        """)
        
        self.content_layout = QHBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(20, 15, 20, 15)
        self.content_layout.setSpacing(15)
        
        # Icon
        self.icon_label = QLabel(self)
        self.icon_label.setFixedSize(32, 32)
        self.icon_label.setStyleSheet("background: transparent;")
        
        # Text
        self.text_label = QLabel(self)
        font = QFont("Sans Serif", 12, QFont.Weight.Bold)
        self.text_label.setFont(font)
        self.text_label.setStyleSheet("background: transparent;")
        
        self.content_layout.addWidget(self.icon_label)
        self.content_layout.addWidget(self.text_label)
        
        self.layout.addWidget(self.content_widget)
        
        # Animation and Timer
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        
        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide_osd)
        
    def show_osd(self, text: str, active: bool, position: str = "bottom-center"):
        self.text_label.setText(text)
        
        # Load icon based on state
        import os
        from PyQt6.QtGui import QPixmap, QIcon
        from PyQt6.QtCore import QSize
        
        assets_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
        icon_path = os.path.join(assets_dir, "icon_active.svg" if active else "icon_inactive.svg")
        
        # Use QIcon to render SVG properly at target size
        icon = QIcon(icon_path)
        if not icon.isNull():
            pixmap = icon.pixmap(QSize(32, 32))
            self.icon_label.setPixmap(pixmap)
        
        self.adjustSize()
        
        # Positioning
        if self.parent():
            screen_rect = self.parent().screen().availableGeometry()
        else:
            # Fallback if no parent
            from PyQt6.QtGui import QGuiApplication
            screen_rect = QGuiApplication.primaryScreen().availableGeometry()
            
        w, h = self.width(), self.height()
        
        if position == "bottom-center":
            x = screen_rect.x() + (screen_rect.width() - w) // 2
            y = screen_rect.y() + screen_rect.height() - h - 50
        elif position == "bottom-right":
            x = screen_rect.x() + screen_rect.width() - w - 20
            y = screen_rect.y() + screen_rect.height() - h - 50
        elif position == "top-center":
            x = screen_rect.x() + (screen_rect.width() - w) // 2
            y = screen_rect.y() + 50
        else: # Default
            x = screen_rect.x() + (screen_rect.width() - w) // 2
            y = screen_rect.y() + screen_rect.height() - h - 50
            
        self.move(x, y)
        
        # Start Fade In
        self.animation.stop()
        self.opacity_effect.setOpacity(0.0)
        self.show()
        
        self.animation.setStartValue(0.0)
        self.animation.setEndValue(1.0)
        self.animation.start()
        
        # Schedule Fade Out
        self.timer.start(2000) # 2 seconds
        
    def hide_osd(self):
        self.animation.stop()
        self.animation.setStartValue(self.opacity_effect.opacity())
        self.animation.setEndValue(0.0)
        self.animation.finished.connect(self._on_fade_out_finished)
        self.animation.start()
        
    def _on_fade_out_finished(self):
        self.animation.finished.disconnect(self._on_fade_out_finished)
        self.hide()
