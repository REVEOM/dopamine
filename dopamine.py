#!/usr/bin/env python3
"""
Dopamine — Universal Linux Screen & Sleep Inhibitor
A universal alternative to GNOME Caffeine that works on KDE, GNOME, XFCE, and all Linux DEs.

Kullanım: python3 dopamine.py
"""

import sys
import os
import fcntl
import signal
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LOCK_FILE = Path.home() / ".config" / "dopamine" / "dopamine.lock"


def check_dependencies():
    """Check required dependencies are available"""
    missing = []
    try:
        import PyQt6
    except ImportError:
        missing.append("PyQt6  →  pip install PyQt6  (or: sudo apt install python3-pyqt6)")

    if missing:
        print("❌ Missing dependencies:")
        for dep in missing:
            print(f"   • {dep}")
        print("\n💡 For all dependencies run: ./install.sh")
        sys.exit(1)


def send_toggle_signal():
    """Send SIGUSR1 to the running instance."""
    if not LOCK_FILE.exists():
        print("Dopamine is not running.")
        sys.exit(1)
        
    try:
        with open(LOCK_FILE, "r") as f:
            pid = int(f.read().strip())
        os.kill(pid, signal.SIGUSR1)
        print("Toggled Dopamine state.")
        sys.exit(0)
    except Exception as e:
        print(f"Error communicating with running instance: {e}")
        sys.exit(1)

def main():
    check_dependencies()
    
    if "--toggle" in sys.argv:
        send_toggle_signal()

    # Ensure config dir exists
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    # Try to acquire lock
    lock_fd = os.open(LOCK_FILE, os.O_CREAT | os.O_RDWR)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # Write PID
        os.ftruncate(lock_fd, 0)
        os.write(lock_fd, str(os.getpid()).encode())
    except BlockingIOError:
        print("Dopamine is already running. Use --toggle to toggle state.")
        sys.exit(1)

    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from src.app import DopamineApp

    # HiDPI scaling
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")

    app = QApplication(sys.argv)
    app.setApplicationName("Dopamine")
    app.setApplicationDisplayName("Dopamine")
    app.setOrganizationName("Dopamine")
    app.setQuitOnLastWindowClosed(False)   # Tray'de yaşamaya devam et

    # Check for system tray support
    from PyQt6.QtWidgets import QSystemTrayIcon
    if not QSystemTrayIcon.isSystemTrayAvailable():
        print("⚠  System tray not found. Your desktop environment might not support it.")

    dopamine = DopamineApp(app)
    
    # Setup Signal handler for toggle
    import signal
    import socket
    
    # In PyQt, to handle signals cleanly without blocking the event loop:
    # We can use a QSocketNotifier or just a simple QTimer.
    # QTimer is easier for polling signal flags, or signal.signal + callback.
    
    def sigusr1_handler(signum, frame):
        # We need to call dopamine.toggle() safely.
        # Python signal handlers run in the main thread, but PyQt might warn.
        # Using a QTimer.singleShot is safe.
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, dopamine.toggle)
        
    signal.signal(signal.SIGUSR1, sigusr1_handler)
    
    # Let Python process signals periodically
    from PyQt6.QtCore import QTimer
    timer = QTimer()
    timer.timeout.connect(lambda: None)
    timer.start(200)
    
    try:
        return app.exec()
    finally:
        # Cleanup lock file
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)
        try:
            LOCK_FILE.unlink()
        except:
            pass

if __name__ == "__main__":
    sys.exit(main())
