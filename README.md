<div align="center">
  <img src="assets/icon_active.svg" width="128" height="128" alt="Dopamine Icon">
  <h1>Dopamine</h1>
  <p><b>Universal Linux Screen & Sleep Inhibitor</b></p>
  <p>A more powerful, universal alternative to GNOME Caffeine that works on any Desktop Environment.</p>
</div>

---

## 🎯 Features

- **Universal Compatibility:** Fully supports KDE Plasma, GNOME, XFCE, MATE, Cinnamon, Budgie, i3/Sway, and more.
- **Robust Fallback Chain:** Automatically tries `systemd-inhibit`, `login1`, `ScreenSaver`, or `xdotool` across Wayland and X11 to ensure it works anywhere.
- **On-Screen Display (OSD):** Elegant, fade-in/out popup notifications for status changes (similar to volume/brightness indicators).
- **Global Hotkey Support:** Toggle via CLI with the `--toggle` argument. Seamlessly integrates with your DE's custom keyboard shortcuts.
- **Modern UI:** Features a sleek dark theme for the settings menu.

## 📦 Installation

Open your terminal and run:

```bash
git clone https://github.com/YOUR_USERNAME/dopamine.git
cd dopamine

# Install dependencies (on Debian/Ubuntu):
# sudo apt install python3-pyqt6 dbus-python

# Or via pip:
pip install -r requirements.txt

# Install System-wide (Adds to App Menu and creates CLI shortcut)
./install.sh
```

## ⌨️ Command Line Interface & Shortcuts

Dopamine can be fully controlled from the terminal or bound to global keyboard shortcuts.

- `dopamine -a` or `--start` : Enable Sleep Inhibitor (Keep awake)
- `dopamine -s` or `--stop` : Disable Sleep Inhibitor (Normal mode)
- `dopamine -t` or `--toggle` : Toggle state
- `dopamine -h` or `--settings` : Open settings menu
- `dopamine -q` or `--quit` : Quit Dopamine

To set a keyboard shortcut, open your **System Settings > Keyboard Shortcuts** and map a new custom shortcut to:

```bash
dopamine -t
```

Now you can enable/disable Dopamine instantly with a keystroke, and you'll see the beautiful OSD popup confirm the action!

## 🛠️ Architecture & Tech Stack

- **Language:** Python 3.8+
- **GUI:** PyQt6
- **IPC:** D-Bus (dbus-python)

## 🤝 Contributing

Pull Requests are always welcome! If you notice any desktop-environment specific bugs, please open an Issue.

---
*Take back control of your screen with Dopamine! ☕*
