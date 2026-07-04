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


def send_signal_to_running(sig):
    """Send a specific signal to the running instance."""
    if not LOCK_FILE.exists():
        print("Dopamine is not running.")
        sys.exit(1)
        
    try:
        with open(LOCK_FILE, "r") as f:
            pid = int(f.read().strip())
        os.kill(pid, sig)
        print("Command sent to running instance.")
        sys.exit(0)
    except Exception as e:
        print(f"Error communicating with running instance: {e}")
        sys.exit(1)

def main():
    check_dependencies()
    
    if "--toggle" in sys.argv:
        send_signal_to_running(signal.SIGUSR1)
    elif "--settings" in sys.argv:
        send_signal_to_running(signal.SIGUSR2)
    elif "--quit" in sys.argv:
        send_signal_to_running(signal.SIGTERM)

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
        print("Dopamine is already running.")
        print("Use: dopamine --toggle | --settings | --quit")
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
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, dopamine.toggle)
        
    def sigusr2_handler(signum, frame):
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, dopamine.show_settings)
        
    def sigterm_handler(signum, frame):
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, dopamine.quit_app)
        
    signal.signal(signal.SIGUSR1, sigusr1_handler)
    signal.signal(signal.SIGUSR2, sigusr2_handler)
    signal.signal(signal.SIGTERM, sigterm_handler)
    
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
