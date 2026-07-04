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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LOCK_FILE = Path.home() / ".config" / "dopamine" / "dopamine.lock"
CMD_FILE = Path.home() / ".config" / "dopamine" / "dopamine.cmd"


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


def send_command_to_running(cmd):
    """Write command to a file and signal the running instance via SIGUSR1."""
    if not LOCK_FILE.exists():
        print("Dopamine is not running.")
        sys.exit(1)
        
    try:
        with open(CMD_FILE, "w") as f:
            f.write(cmd)
            
        with open(LOCK_FILE, "r") as f:
            pid = int(f.read().strip())
        os.kill(pid, signal.SIGUSR1)
        sys.exit(0)
    except Exception as e:
        print(f"Error communicating with running instance: {e}")
        sys.exit(1)

def main():
    check_dependencies()
    
    # Parse Arguments
    if "-a" in sys.argv or "--start" in sys.argv:
        send_command_to_running("start")
    elif "-s" in sys.argv or "--stop" in sys.argv:
        send_command_to_running("stop")
    elif "-q" in sys.argv or "--quit" in sys.argv:
        send_command_to_running("quit")
    elif "-h" in sys.argv or "--settings" in sys.argv:
        send_command_to_running("settings")
    elif "-t" in sys.argv or "--toggle" in sys.argv:
        send_command_to_running("toggle")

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
        print("Use: dopamine [-a start] [-s stop] [-h settings] [-q quit] [-t toggle]")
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
    
    # Setup Signal handler for commands
    def sigusr1_handler(signum, frame):
        try:
            if CMD_FILE.exists():
                with open(CMD_FILE, "r") as f:
                    cmd = f.read().strip()
                CMD_FILE.unlink(missing_ok=True)
                
                from PyQt6.QtCore import QTimer
                if cmd == "start":
                    QTimer.singleShot(0, lambda: dopamine.set_active(True))
                elif cmd == "stop":
                    QTimer.singleShot(0, lambda: dopamine.set_active(False))
                elif cmd == "toggle":
                    QTimer.singleShot(0, dopamine.toggle)
                elif cmd == "settings":
                    QTimer.singleShot(0, dopamine.show_settings)
                elif cmd == "quit":
                    QTimer.singleShot(0, dopamine.quit_app)
        except Exception as e:
            print(f"Error reading command: {e}")
            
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
            CMD_FILE.unlink(missing_ok=True)
        except:
            pass

if __name__ == "__main__":
    sys.exit(main())
