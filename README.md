<div align="center">
  <img src="assets/icon_active.svg" width="128" height="128" alt="Dopamine Icon">
  <h1>Dopamine</h1>
  <p><b>Evrensel Linux Ekran Koruyucu & Uyku Engelleyici</b></p>
  <p>GNOME Caffeine'in tüm masaüstü ortamlarında çalışan, daha yetenekli ve gelişmiş versiyonu.</p>
</div>

---

## 🎯 Özellikler

- **Evrensel Uyumluluk:** KDE Plasma, GNOME, XFCE, MATE, Cinnamon, Budgie, i3/Sway gibi popüler masaüstü ortamlarını tam destekler.
- **Güçlü Fallback Zinciri:** Wayland ve X11 üzerinde `systemd-inhibit`, `login1`, `ScreenSaver` veya `xdotool` yöntemlerini dener, her sistemde sorunsuz çalışır.
- **Ekran Bildirimleri (OSD):** Ses/Parlaklık değiştirirken çıkan bildirimler gibi şık ekran üzeri (On-Screen Display) bildirimlere sahiptir.
- **Klavye Kısayolu Desteği:** `--toggle` komutu ile her yerden tek tuşla aktifleştirilebilir/pasifleştirilebilir. (Single Instance çalışır, eski pencereyi kullanır).
- **Modern Arayüz:** Karanlık tema (Dark Theme) destekli, şık ayarlar menüsü.

## 📦 Kurulum

Terminali açın ve şu komutları sırayla girin:

```bash
git clone https://github.com/KULLANICI_ADINIZ/dopamine.git
cd dopamine

# Bağımlılıkları kurun (Debian/Ubuntu için):
# sudo apt install python3-pyqt6 dbus-python

# Veya pip ile:
pip install -r requirements.txt

# Sisteme Kur (Uygulama Menüsüne ve Kısayollara ekler)
./install.sh
```

## ⌨️ Kısayol Ekleme (Önerilen)

Dopamine'i menüden başlatmak yerine, **Sistem Ayarlarınızın Kısayol Menüsüne** girin ve yeni bir kısayol oluşturup komut olarak şunu girin:

```bash
dopamine --toggle
```

Bu sayede istediğiniz zaman tek tuşla Dopamine'i (aktif/pasif) hale getirebilirsiniz! Ekranın altında OSD bildirimini göreceksiniz.

## 🛠️ Mimari ve Teknolojiler

- **Dil:** Python 3.8+
- **Arayüz:** PyQt6
- **İletişim:** D-Bus (dbus-python)

## 🤝 Katkıda Bulunma

PR'lar (Pull Requests) her zaman kabul edilir. Masaüstü ortamı bazlı hatalar fark ederseniz lütfen bir Issue açın!

---
*Dopamine ile ekranınızın kontrolünü geri alın! ☕*
