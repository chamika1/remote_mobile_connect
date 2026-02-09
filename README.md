# 📱 Phone Controller

<div align="center">

**ඔයාගේ Android phone එක browser එකෙන් control කරන්න!** 🚀

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![Android](https://img.shields.io/badge/Android-5.0+-brightgreen.svg)](https://www.android.com/)
[![License](https://img.shields.io/badge/License-Free-orange.svg)](LICENSE)

*Control your Android phone from any device via WiFi - No root required!*

[Features](#-features) • [Screenshots](#-preview) • [Quick Start](#-quick-start) • [Documentation](#-documentation)

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 📱 Communication
- 💬 **SMS Messages** - View & send messages
- 📞 **Call Control** - Make, answer, end calls
- 👥 **Contacts** - Browse & export all contacts
- 🔔 **Notifications** - Real-time notification viewer

</td>
<td width="50%">

### 🎮 Control & Media
- 🎯 **Remote Control** - Open apps, type text
- 📸 **Camera** - Live preview & capture
- 🖼️ **Gallery** - Browse & download photos
- 📲 **Device Info** - Complete phone specs

</td>
</tr>
</table>

### 🌟 Highlights

✅ **Web-based Interface** - Access from any browser (PC, tablet, phone)  
✅ **WiFi Connection** - No USB needed after setup  
✅ **Real-time Updates** - Auto-refresh every 5 seconds  
✅ **Beautiful UI** - Modern dark theme with smooth animations  
✅ **No Root Required** - Works on all Android 5.0+ devices  
✅ **Multi-device Access** - Control from anywhere on your network  

---

## 🖼️ Preview

```
┌─────────────────────────────────────────────────────────┐
│  📱 Phone Controller              🔋 85%  📶 Connected  │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Messages | Calls | Contacts | Notifications |         │
│  Control | Camera | Gallery | Device Info             │
│                                                         │
│  ┌───────────────────────────────────────────────┐    │
│  │  📱 Messages                                   │    │
│  │  ─────────────────────────────────────────    │    │
│  │  John Doe                           2:30 PM    │    │
│  │  Hey, are you free tonight?                    │    │
│  │                                                │    │
│  │  Mom                                12:15 PM    │    │
│  │  Don't forget to buy milk!                     │    │
│  └───────────────────────────────────────────────┘    │
│                                                         │
│  ┌─────────────────────────────────────┐              │
│  │  Phone Number: +94771234567          │              │
│  │  Message: Hello from PC!             │              │
│  │  [ Send SMS ]                        │              │
│  └─────────────────────────────────────┘              │
└─────────────────────────────────────────────────────────┘
```

*Premium dark theme with gradient backgrounds and smooth animations*

---

## 🚀 Quick Start

### 1. Install & Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Setup phone (USB connected, first time only)
adb tcpip 5555
```

### 2. Run Server
```bash
python app.py
```
හෝ double-click: **`run.bat`**

### 3. Connect
1. Open browser: **http://localhost:5000**
2. Enter phone IP address
3. Click "Connect"
4. **Done!** 🎉

> **Need help?** See [**SETUP.md**](SETUP.md) for detailed installation guide

---

## 📖 Documentation

| File | Description |
|------|-------------|
| **[SETUP.md](SETUP.md)** | 📦 Complete setup & installation guide |
| **[USAGE.md](USAGE.md)** | 🎮 How to use all features |

---

## 🛠️ Requirements

| Component | Version |
|-----------|---------|
| Python | 3.8+ |
| Android | 5.0+ (Lollipop) |
| ADB | Latest |
| Network | WiFi (same network) |

**Download ADB:** https://developer.android.com/studio/releases/platform-tools

---

## 💡 How It Works

```mermaid
graph LR
    A[Your PC] -->|WiFi| B[Your Phone]
    B -->|ADB Protocol| A
    A -->|Web Browser| C[Phone Controller]
    C -->|Commands| B
    B -->|Data| C
```

1. **Setup**: Connect phone via USB once, enable WiFi debugging
2. **Connect**: Phone & PC on same WiFi network
3. **Control**: Access web interface from any browser
4. **Enjoy**: Full phone control wirelessly! 🎊

---

## 🎨 Tech Stack

- **Backend**: Python + Flask
- **Frontend**: HTML5, CSS3 (Modern UI), Vanilla JavaScript
- **Protocol**: ADB (Android Debug Bridge)
- **Communication**: REST API
- **Design**: Dark theme, gradients, animations

---

## 📱 Supported Features by Tab

| Tab | Features | Status |
|-----|----------|--------|
| **Messages** | View SMS, Send SMS | ✅ Working |
| **Calls** | Make calls, View history, Answer/End | ✅ Working |
| **Contacts** | Browse, Search, Export CSV | ✅ Working |
| **Notifications** | Real-time viewer | ✅ Working |
| **Control** | Open apps, Type text, Navigate, Screenshots | ✅ Working |
| **Camera** | Live preview, Capture photos | ✅ Working |
| **Gallery** | Browse photos, Download | ✅ Working |
| **Device Info** | Complete specs, Battery status | ✅ Working |

---

## 🔒 Security & Privacy

⚠️ **Important Notes:**

- Runs on **local network only** - not exposed to internet
- **USB debugging** gives full device access - only enable for trusted PCs
- Don't expose **port 5000** to public internet
- Use with **trusted devices** only
- Disable USB debugging when not in use

---

## 🌐 Multi-device Access

Access from **any device** on your network:

```
http://YOUR_PC_IP:5000
```

Example: `http://192.168.1.50:5000`

**Find PC IP:**
```bash
ipconfig
```

---

## ⚡ Quick Commands

| Command | Description |
|---------|-------------|
| `python app.py` | Start server |
| `.\run.bat` | Start server (Windows) |
| `.\diagnose.bat` | Diagnostic tool |
| `adb devices` | Check connection |
| `adb connect <IP>:5555` | Connect to phone |

---

## ⚠️ Troubleshooting

### ADB not found?
- Download & install Android Platform Tools
- Add `C:\platform-tools` to Windows PATH
- **Restart terminal**

### Can't connect via WiFi?
- Ensure same WiFi network
- Run `adb tcpip 5555` with USB first
- Check firewall settings

### Connection keeps dropping?
- Enable "Stay Awake" in Developer Options
- Disable battery optimization for ADB

> **More help?** Check [**SETUP.md**](SETUP.md) troubleshooting section

---

## 📊 API Endpoints

REST API available for advanced users:

```
POST /api/connect         - Connect to phone
GET  /api/sms             - List messages
POST /api/sms/send        - Send message
POST /api/call            - Make call
GET  /api/notifications   - List notifications
POST /api/screenshot      - Take screenshot
GET  /api/camera/preview  - Camera preview
GET  /api/gallery/list    - List photos
... and more!
```

> **Full API docs:** See [**USAGE.md**](USAGE.md)

---

## 🎯 Use Cases

- 📱 **Remote Phone Access** - Control phone from desk
- 💬 **Quick Messaging** - Send SMS from PC keyboard
- 📸 **Camera Monitoring** - View live camera feed
- 🖼️ **Photo Management** - Browse & download photos
- 🔔 **Notification Monitor** - See all notifications on big screen
- 👥 **Contact Backup** - Export contacts to CSV

---

## 💝 Credits

Built with ❤️ using:
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Android Debug Bridge (ADB)](https://developer.android.com/studio/command-line/adb) - Device communication
- Modern web technologies

---

## 📜 License

**Free for personal and educational use.**

---

## 🤝 Contributing

Found a bug? Have a feature request? Feel free to:
- Report issues
- Submit pull requests
- Share feedback

---

## ⭐ Star This Project

If you find this useful, give it a star! ⭐

---

<div align="center">

**📱 Control Your Phone. Anywhere. Anytime. 🚀**

*Made with 💙 for easy wireless phone control*

[Setup Guide](SETUP.md) • [Usage Guide](USAGE.md)

---

**දැන් ඔයාගේ phone එක PC එකෙන් control කරන්න පුළුවන්! 🎊**

</div>
