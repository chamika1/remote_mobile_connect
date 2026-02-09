# 📱 Phone Controller - Setup Guide

කොහොමද ඔයාගේ Android phone එක PC එකෙන් control කරන්නේ setup කරන්නේ.

---

## 🚀 Quick Setup Steps

### 1️⃣ Install ADB (Android Platform Tools)

**Download කරන්න:**
👉 https://developer.android.com/studio/releases/platform-tools

**Installation:**
1. ZIP file එක extract කරන්න `C:\platform-tools` එකට
2. Windows PATH එකට add කරන්න:
   - `Win + X` press කරලා "System" select කරන්න
   - "Advanced system settings" click කරන්න
   - "Environment Variables" click කරන්න
   - "System variables" වල "Path" එක find කරලා "Edit" click කරන්න
   - "New" click කරලා add කරන්න: `C:\platform-tools`
   - හැම window එකම "OK" කරන්න
3. **PowerShell/Command Prompt restart කරන්න** (වැදගත්!)

**Verify කරන්න:**
```bash
adb version
```
මෙහෙම පෙන්වන්න ඕන: `Android Debug Bridge version 1.0.41`

---

### 2️⃣ Install Python Dependencies

```bash
pip install -r requirements.txt
```

හෝ double-click කරන්න: `setup.bat`

---

### 3️⃣ Prepare Your Phone

**Enable Developer Options:**
1. **Settings** → **About Phone**
2. **Build Number** එක 7 පාර tap කරන්න
3. "You are now a developer!" කියලා message එකක් එනවා

**Enable USB Debugging:**
1. **Settings** → **Developer Options**
2. **USB Debugging** enable කරන්න
3. (Optional) **Stay Awake** enable කරන්න - screen on තියෙයි charging වෙද්දී

---

### 4️⃣ First-Time USB Connection

1. Phone එක USB cable එකෙන් PC එකට connect කරන්න
2. Phone එකෙ "Allow USB debugging?" prompt එක approve කරන්න
3. "Always allow from this computer" check කරන්න
4. OK click කරන්න

**Verify connection:**
```bash
adb devices
```

**Enable WiFi mode:**
```bash
adb tcpip 5555
```

හෝ double-click කරන්න: `enable_wifi.bat`

5. දැන් USB cable එක disconnect කරන්න 🔌❌

---

### 5️⃣ Find Your Phone's IP Address

1. Phone එකෙ **Settings** → **WiFi**
2. ඔයාගේ WiFi network එක tap කරන්න
3. **IP Address** එක note කරන්න (උදා: 192.168.1.100)

---

### 6️⃣ Run the Server

Double-click කරන්න: `run.bat`

හෝ command line එකෙන්:
```bash
python app.py
```

---

### 7️⃣ Connect Your Phone

1. Browser එක open කරන්න: **http://localhost:5000**
2. "Connect Phone" button එක click කරන්න
3. Phone එකේ IP address එක දාන්න (උදා: 192.168.1.100)
4. Port: **5555**
5. "Connect" click කරන්න

**🎉 Done! දැන් ඔයාටe phone එක PC එකෙන් control කරන්න පුළුවන්!**

---

## 🔧 Requirements

✅ Python 3.8 හෝ ඊට වැඩි  
✅ Android 5.0 (Lollipop) හෝ ඊට වැඩි  
✅ ADB (Android Platform Tools)  
✅ Phone එක සහ PC එක same WiFi network එකේ තියෙන්න ඕන  

---

## ⚠️ Troubleshooting

### ADB not recognized
- `C:\platform-tools` PATH එකට add කරලා තියෙනවද verify කරන්න
- Terminal/PowerShell **RESTART** කරන්න
- නව PowerShell window එකක් open කරලා test කරන්න

### Cannot connect via WiFi
- Phone එක සහ PC එක **same WiFi network** එකේද check කරන්න
- USB connect කරලා `adb tcpip 5555` again run කරන්න
- Firewall එක port 5555 block කරනවද check කරන්න
- සමහර phones වලට WiFi ADB එක enable කරන්න root permission ඕන වෙන්න පුළුවන්

### Connection drops frequently
- **Developer Options** → **Stay Awake** enable කරන්න
- ADB එක සඳහා battery optimization disable කරන්න
- Phone එකේ screen on තියෙන්න use කරද්දී

### Permissions denied
- Phone එකෙ හැම permission prompt එකම grant කරන්න
- සමහර features වලට root access ඕන වෙන්න පුළුවන්

---

## 📡 Access from Other Devices (Optional)

Network එකේ තියෙන වෙනත් devices වලින් access කරන්න:

1. PC එකේ IP address එක find කරන්න:
```bash
ipconfig
```

2. වෙනත් device එකෙන් browser එකෙන් යන්න:
```
http://YOUR_PC_IP:5000
```

උදාහරණය: `http://192.168.1.50:5000`

---

## 💡 Pro Tips

✅ **Stay Awake enable කරන්න** - Developer Options වල  
✅ **Battery optimization disable කරන්න** - ADB එක සඳහා  
✅ **5GHz WiFi use කරන්න** - වැඩි performance එකකට  
✅ **USB connection ඕන වෙන්නේ first time එකට විතරක්** - ඊට පස්සේ හැම දේම wireless!  

---

## 🔒 Security Notes

⚠️ මේක run වෙන්නේ ඔයාගේ local network එකේ විතරක්  
⚠️ Port 5000 internet එකට expose කරන්න එපා  
⚠️ විශ්වාස කරන devices වලට විතරක් connect කරන්න  
⚠️ USB debugging මගින් device එකට full access එකක් ලැබෙනවා  

---

**Setup complete! දැන් USAGE.md බලලා features use කරන්න! 🚀**
