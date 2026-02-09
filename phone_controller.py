"""
Phone Controller - Connect and control your Android phone via WiFi
Features: Messages, Calls, Notifications, Screen Control, File Transfer
"""

import sys
import os
import subprocess
import json
import time
from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QTextEdit, 
                             QLineEdit, QListWidget, QTabWidget, QMessageBox,
                             QSystemTrayIcon, QMenu, QStatusBar, QGroupBox,
                             QGridLayout, QScrollArea, QDialog)
from PyQt6.QtCore import QTimer, Qt, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QIcon, QPixmap, QFont, QAction
import qrcode
from io import BytesIO

class ADBManager:
    """Manage ADB connections and operations"""
    
    def __init__(self):
        self.device_id = None
        self.connected = False
        
    def initialize_adb(self):
        """Initialize ADB client"""
        try:
            # Check if ADB is available
            result = subprocess.run(
                ['adb', 'version'],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except Exception as e:
            print(f"Error initializing ADB: {e}")
            return False
    
    def _run_adb_command(self, command):
        """Helper to run ADB commands"""
        try:
            if self.device_id:
                cmd = ['adb', '-s', self.device_id] + command
            else:
                cmd = ['adb'] + command
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            return result
        except Exception as e:
            print(f"Error running ADB command: {e}")
            return None
    
    def connect_wifi(self, ip_address, port=5555):
        """Connect to phone via WiFi"""
        try:
            # Connect to device
            result = subprocess.run(
                ['adb', 'connect', f'{ip_address}:{port}'],
                capture_output=True,
                text=True
            )
            
            if "connected" in result.stdout.lower():
                devices = self.client.devices()
                if devices:
                    self.device = devices[0]
                    self.connected = True
                    return True, "Connected successfully!"
            return False, result.stdout
        except Exception as e:
            return False, str(e)
    
    def disconnect(self):
        """Disconnect from phone"""
        try:
            if self.device:
                subprocess.run(['adb', 'disconnect'], capture_output=True)
                self.device = None
                self.connected = False
            return True
        except Exception as e:
            print(f"Error disconnecting: {e}")
            return False
    
    def get_notifications(self):
        """Get recent notifications"""
        try:
            if not self.device:
                return []
            
            # Dump notification service
            result = self.device.shell('dumpsys notification')
            notifications = self._parse_notifications(result)
            return notifications
        except Exception as e:
            print(f"Error getting notifications: {e}")
            return []
    
    def _parse_notifications(self, dump):
        """Parse notification dump"""
        # Simplified notification parsing
        notifications = []
        lines = dump.split('\n')
        
        current_notif = {}
        for line in lines:
            if 'NotificationRecord' in line:
                if current_notif:
                    notifications.append(current_notif)
                current_notif = {}
            elif 'pkg=' in line and current_notif is not None:
                pkg = line.split('pkg=')[1].split()[0]
                current_notif['package'] = pkg
            elif 'title=' in line and current_notif is not None:
                title = line.split('title=')[1].strip()
                current_notif['title'] = title
            elif 'text=' in line and current_notif is not None:
                text = line.split('text=')[1].strip()
                current_notif['text'] = text
        
        return notifications[:20]  # Return last 20 notifications
    
    def get_sms_messages(self):
        """Get SMS messages"""
        try:
            if not self.device:
                return []
            
            # Query SMS content provider
            result = self.device.shell(
                'content query --uri content://sms/inbox --projection address,body,date'
            )
            messages = self._parse_sms(result)
            return messages
        except Exception as e:
            print(f"Error getting SMS: {e}")
            return []
    
    def _parse_sms(self, result):
        """Parse SMS query result"""
        messages = []
        try:
            lines = result.strip().split('\n')
            for line in lines:
                if 'Row:' in line:
                    parts = line.split(',')
                    message = {}
                    for part in parts:
                        if 'address=' in part:
                            message['sender'] = part.split('=')[1].strip()
                        elif 'body=' in part:
                            message['body'] = part.split('=', 1)[1].strip()
                        elif 'date=' in part:
                            timestamp = int(part.split('=')[1].strip())
                            message['date'] = datetime.fromtimestamp(timestamp/1000).strftime('%Y-%m-%d %H:%M')
                    if message:
                        messages.append(message)
        except Exception as e:
            print(f"Error parsing SMS: {e}")
        
        return messages[:50]  # Return last 50 messages
    
    def send_sms(self, number, message):
        """Send SMS message"""
        try:
            if not self.device:
                return False, "Device not connected"
            
            # Use am command to send SMS
            cmd = f'am start -a android.intent.action.SENDTO -d sms:{number} --es sms_body "{message}" --ez exit_on_sent true'
            self.device.shell(cmd)
            
            # Auto-send using input keyevent
            time.sleep(1)
            self.device.shell('input keyevent 22')  # Move to send button
            self.device.shell('input keyevent 66')  # Press enter/send
            
            return True, "Message sent"
        except Exception as e:
            return False, str(e)
    
    def make_call(self, number):
        """Make a phone call"""
        try:
            if not self.device:
                return False, "Device not connected"
            
            cmd = f'am start -a android.intent.action.CALL -d tel:{number}'
            self.device.shell(cmd)
            return True, f"Calling {number}..."
        except Exception as e:
            return False, str(e)
    
    def answer_call(self):
        """Answer incoming call"""
        try:
            if not self.device:
                return False
            
            # Simulate swipe to answer (coordinates may vary by device)
            self.device.shell('input keyevent 5')  # KEYCODE_CALL
            return True
        except Exception as e:
            print(f"Error answering call: {e}")
            return False
    
    def end_call(self):
        """End active call"""
        try:
            if not self.device:
                return False
            
            self.device.shell('input keyevent 6')  # KEYCODE_ENDCALL
            return True
        except Exception as e:
            print(f"Error ending call: {e}")
            return False
    
    def open_app(self, package_name):
        """Open an app"""
        try:
            if not self.device:
                return False
            
            cmd = f'monkey -p {package_name} -c android.intent.category.LAUNCHER 1'
            self.device.shell(cmd)
            return True
        except Exception as e:
            print(f"Error opening app: {e}")
            return False
    
    def screenshot(self):
        """Take screenshot"""
        try:
            if not self.device:
                return None
            
            result = self.device.screencap()
            return result
        except Exception as e:
            print(f"Error taking screenshot: {e}")
            return None
    
    def input_tap(self, x, y):
        """Tap at coordinates"""
        try:
            if not self.device:
                return False
            
            self.device.shell(f'input tap {x} {y}')
            return True
        except Exception as e:
            print(f"Error tapping: {e}")
            return False
    
    def input_text(self, text):
        """Input text"""
        try:
            if not self.device:
                return False
            
            # Escape special characters
            text = text.replace(' ', '%s')
            self.device.shell(f'input text "{text}"')
            return True
        except Exception as e:
            print(f"Error inputting text: {e}")
            return False
    
    def get_battery_info(self):
        """Get battery information"""
        try:
            if not self.device:
                return "N/A"
            
            result = self.device.shell('dumpsys battery')
            level = None
            for line in result.split('\n'):
                if 'level:' in line:
                    level = line.split(':')[1].strip()
                    break
            
            return f"{level}%" if level else "N/A"
        except Exception as e:
            return "N/A"


class UpdateThread(QThread):
    """Background thread for updating data"""
    
    notifications_updated = pyqtSignal(list)
    messages_updated = pyqtSignal(list)
    battery_updated = pyqtSignal(str)
    
    def __init__(self, adb_manager):
        super().__init__()
        self.adb_manager = adb_manager
        self.running = True
    
    def run(self):
        """Run update loop"""
        while self.running:
            if self.adb_manager.connected:
                # Update notifications
                notifications = self.adb_manager.get_notifications()
                self.notifications_updated.emit(notifications)
                
                # Update messages
                messages = self.adb_manager.get_sms_messages()
                self.messages_updated.emit(messages)
                
                # Update battery
                battery = self.adb_manager.get_battery_info()
                self.battery_updated.emit(battery)
            
            # Wait 5 seconds before next update
            time.sleep(5)
    
    def stop(self):
        """Stop the thread"""
        self.running = False


class ConnectDialog(QDialog):
    """Dialog for connecting to phone"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Connect to Phone")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout()
        
        # Instructions
        instructions = QLabel(
            "<h3>Connect Your Phone via WiFi</h3>"
            "<p><b>Step 1:</b> Enable USB Debugging on your phone<br>"
            "<b>Step 2:</b> Connect phone to PC via USB cable<br>"
            "<b>Step 3:</b> Run this command in terminal:<br>"
            "<code>adb tcpip 5555</code><br>"
            "<b>Step 4:</b> Disconnect USB cable<br>"
            "<b>Step 5:</b> Enter your phone's IP address below<br>"
            "(Find in Settings > About Phone > Status > IP Address)</p>"
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        # IP Address input
        ip_layout = QHBoxLayout()
        ip_layout.addWidget(QLabel("Phone IP Address:"))
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("192.168.1.xxx")
        ip_layout.addWidget(self.ip_input)
        layout.addLayout(ip_layout)
        
        # Port input
        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("Port:"))
        self.port_input = QLineEdit("5555")
        port_layout.addWidget(self.port_input)
        layout.addLayout(port_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        connect_btn = QPushButton("Connect")
        connect_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(connect_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_connection_info(self):
        """Get IP and port"""
        return self.ip_input.text(), self.port_input.text()


class PhoneControllerApp(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.adb_manager = ADBManager()
        self.update_thread = None
        self.setWindowTitle("Phone Controller - WiFi Control")
        self.setMinimumSize(1000, 700)
        self.setup_ui()
        self.setup_tray()
        
        # Initialize ADB
        if self.adb_manager.initialize_adb():
            self.status_bar.showMessage("ADB initialized. Ready to connect.")
        else:
            QMessageBox.warning(self, "ADB Error", 
                              "ADB not found. Please install Android Platform Tools.")
    
    def setup_ui(self):
        """Setup user interface"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Top bar with connection status
        top_bar = QHBoxLayout()
        
        self.status_label = QLabel("Status: Disconnected")
        self.status_label.setStyleSheet("color: red; font-weight: bold;")
        top_bar.addWidget(self.status_label)
        
        self.battery_label = QLabel("Battery: N/A")
        top_bar.addWidget(self.battery_label)
        
        top_bar.addStretch()
        
        self.connect_btn = QPushButton("Connect Phone")
        self.connect_btn.clicked.connect(self.show_connect_dialog)
        top_bar.addWidget(self.connect_btn)
        
        self.disconnect_btn = QPushButton("Disconnect")
        self.disconnect_btn.clicked.connect(self.disconnect_phone)
        self.disconnect_btn.setEnabled(False)
        top_bar.addWidget(self.disconnect_btn)
        
        main_layout.addLayout(top_bar)
        
        # Tab widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Messages tab
        self.messages_tab = self.create_messages_tab()
        self.tabs.addTab(self.messages_tab, "📱 Messages")
        
        # Calls tab
        self.calls_tab = self.create_calls_tab()
        self.tabs.addTab(self.calls_tab, "📞 Calls")
        
        # Notifications tab
        self.notifications_tab = self.create_notifications_tab()
        self.tabs.addTab(self.notifications_tab, "🔔 Notifications")
        
        # Control tab
        self.control_tab = self.create_control_tab()
        self.tabs.addTab(self.control_tab, "🎮 Control")
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        # Apply modern styling
        self.apply_styles()
    
    def create_messages_tab(self):
        """Create messages tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Message list
        list_label = QLabel("<h3>📨 SMS Messages</h3>")
        layout.addWidget(list_label)
        
        self.message_list = QListWidget()
        layout.addWidget(self.message_list)
        
        # Send message section
        send_group = QGroupBox("Send New Message")
        send_layout = QVBoxLayout()
        
        number_layout = QHBoxLayout()
        number_layout.addWidget(QLabel("Phone Number:"))
        self.sms_number_input = QLineEdit()
        self.sms_number_input.setPlaceholderText("+94 71 234 5678")
        number_layout.addWidget(self.sms_number_input)
        send_layout.addLayout(number_layout)
        
        message_layout = QVBoxLayout()
        message_layout.addWidget(QLabel("Message:"))
        self.sms_message_input = QTextEdit()
        self.sms_message_input.setMaximumHeight(100)
        self.sms_message_input.setPlaceholderText("Type your message here...")
        message_layout.addWidget(self.sms_message_input)
        send_layout.addLayout(message_layout)
        
        send_btn = QPushButton("📤 Send Message")
        send_btn.clicked.connect(self.send_sms)
        send_layout.addWidget(send_btn)
        
        send_group.setLayout(send_layout)
        layout.addWidget(send_group)
        
        refresh_btn = QPushButton("🔄 Refresh Messages")
        refresh_btn.clicked.connect(self.refresh_messages)
        layout.addWidget(refresh_btn)
        
        return widget
    
    def create_calls_tab(self):
        """Create calls tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Call controls
        controls_group = QGroupBox("📞 Call Controls")
        controls_layout = QVBoxLayout()
        
        # Make call
        make_call_layout = QHBoxLayout()
        make_call_layout.addWidget(QLabel("Phone Number:"))
        self.call_number_input = QLineEdit()
        self.call_number_input.setPlaceholderText("+94 71 234 5678")
        make_call_layout.addWidget(self.call_number_input)
        
        call_btn = QPushButton("📞 Make Call")
        call_btn.clicked.connect(self.make_call)
        make_call_layout.addWidget(call_btn)
        
        controls_layout.addLayout(make_call_layout)
        
        # Answer/End call buttons
        call_actions = QHBoxLayout()
        
        answer_btn = QPushButton("✅ Answer Call")
        answer_btn.clicked.connect(self.answer_call)
        call_actions.addWidget(answer_btn)
        
        end_btn = QPushButton("❌ End Call")
        end_btn.clicked.connect(self.end_call)
        call_actions.addWidget(end_btn)
        
        controls_layout.addLayout(call_actions)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)
        
        # Quick dial section
        quick_dial_group = QGroupBox("⚡ Quick Dial")
        quick_dial_layout = QGridLayout()
        
        # Sample quick dial buttons
        for i in range(1, 10):
            btn = QPushButton(str(i))
            btn.setMinimumHeight(50)
            btn.clicked.connect(lambda checked, n=i: self.add_to_dial(str(n)))
            quick_dial_layout.addWidget(btn, (i-1)//3, (i-1)%3)
        
        btn_0 = QPushButton("0")
        btn_0.setMinimumHeight(50)
        btn_0.clicked.connect(lambda: self.add_to_dial("0"))
        quick_dial_layout.addWidget(btn_0, 3, 1)
        
        quick_dial_group.setLayout(quick_dial_layout)
        layout.addWidget(quick_dial_group)
        
        layout.addStretch()
        
        return widget
    
    def create_notifications_tab(self):
        """Create notifications tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Notifications list
        list_label = QLabel("<h3>🔔 Recent Notifications</h3>")
        layout.addWidget(list_label)
        
        self.notification_list = QListWidget()
        layout.addWidget(self.notification_list)
        
        refresh_btn = QPushButton("🔄 Refresh Notifications")
        refresh_btn.clicked.connect(self.refresh_notifications)
        layout.addWidget(refresh_btn)
        
        return widget
    
    def create_control_tab(self):
        """Create phone control tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # App shortcuts
        apps_group = QGroupBox("📱 App Shortcuts")
        apps_layout = QGridLayout()
        
        apps = [
            ("WhatsApp", "com.whatsapp"),
            ("Facebook", "com.facebook.katana"),
            ("Messenger", "com.facebook.orca"),
            ("Instagram", "com.instagram.android"),
            ("Chrome", "com.android.chrome"),
            ("Settings", "com.android.settings"),
        ]
        
        for i, (name, package) in enumerate(apps):
            btn = QPushButton(name)
            btn.clicked.connect(lambda checked, p=package: self.open_app(p))
            apps_layout.addWidget(btn, i//3, i%3)
        
        apps_group.setLayout(apps_layout)
        layout.addWidget(apps_group)
        
        # Input controls
        input_group = QGroupBox("⌨️ Input Controls")
        input_layout = QVBoxLayout()
        
        text_layout = QHBoxLayout()
        text_layout.addWidget(QLabel("Type Text:"))
        self.input_text_field = QLineEdit()
        text_layout.addWidget(self.input_text_field)
        
        type_btn = QPushButton("Send")
        type_btn.clicked.connect(self.send_text_input)
        text_layout.addWidget(type_btn)
        
        input_layout.addLayout(text_layout)
        
        # Special keys
        keys_layout = QHBoxLayout()
        
        home_btn = QPushButton("🏠 Home")
        home_btn.clicked.connect(lambda: self.send_keyevent(3))
        keys_layout.addWidget(home_btn)
        
        back_btn = QPushButton("⬅️ Back")
        back_btn.clicked.connect(lambda: self.send_keyevent(4))
        keys_layout.addWidget(back_btn)
        
        recent_btn = QPushButton("📱 Recent")
        recent_btn.clicked.connect(lambda: self.send_keyevent(187))
        keys_layout.addWidget(recent_btn)
        
        input_layout.addLayout(keys_layout)
        
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # Screenshot
        screenshot_btn = QPushButton("📸 Take Screenshot")
        screenshot_btn.clicked.connect(self.take_screenshot)
        layout.addWidget(screenshot_btn)
        
        layout.addStretch()
        
        return widget
    
    def apply_styles(self):
        """Apply modern styling"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e2e;
            }
            QWidget {
                background-color: #1e1e2e;
                color: #cdd6f4;
                font-family: 'Segoe UI', Arial;
                font-size: 10pt;
            }
            QPushButton {
                background-color: #89b4fa;
                color: #1e1e2e;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #74c7ec;
            }
            QPushButton:pressed {
                background-color: #89dceb;
            }
            QLineEdit, QTextEdit {
                background-color: #313244;
                border: 2px solid #45475a;
                border-radius: 6px;
                padding: 6px;
                color: #cdd6f4;
            }
            QLineEdit:focus, QTextEdit:focus {
                border-color: #89b4fa;
            }
            QListWidget {
                background-color: #181825;
                border: 2px solid #313244;
                border-radius: 6px;
                padding: 4px;
            }
            QGroupBox {
                border: 2px solid #45475a;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QTabWidget::pane {
                border: 2px solid #45475a;
                border-radius: 6px;
                background-color: #1e1e2e;
            }
            QTabBar::tab {
                background-color: #313244;
                color: #cdd6f4;
                padding: 8px 20px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTabBar::tab:selected {
                background-color: #89b4fa;
                color: #1e1e2e;
                font-weight: bold;
            }
            QStatusBar {
                background-color: #313244;
                color: #cdd6f4;
            }
        """)
    
    def setup_tray(self):
        """Setup system tray"""
        self.tray_icon = QSystemTrayIcon(self)
        # You can add an icon here if you have one
        # self.tray_icon.setIcon(QIcon("icon.png"))
        
        tray_menu = QMenu()
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.quit)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
    
    def show_connect_dialog(self):
        """Show connection dialog"""
        dialog = ConnectDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            ip, port = dialog.get_connection_info()
            if ip:
                self.connect_phone(ip, int(port))
            else:
                QMessageBox.warning(self, "Error", "Please enter IP address")
    
    def connect_phone(self, ip, port):
        """Connect to phone"""
        self.status_bar.showMessage(f"Connecting to {ip}:{port}...")
        
        success, message = self.adb_manager.connect_wifi(ip, port)
        
        if success:
            self.status_label.setText("Status: Connected")    
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
            self.connect_btn.setEnabled(False)
            self.disconnect_btn.setEnabled(True)
            self.status_bar.showMessage(f"Connected to {ip}:{port}")
            
            # Start update thread
            self.update_thread = UpdateThread(self.adb_manager)
            self.update_thread.notifications_updated.connect(self.update_notifications_list)
            self.update_thread.messages_updated.connect(self.update_messages_list)
            self.update_thread.battery_updated.connect(self.update_battery)
            self.update_thread.start()
            
            # Initial data load
            self.refresh_messages()
            self.refresh_notifications()
            
            QMessageBox.information(self, "Success", "Phone connected successfully!")
        else:
            QMessageBox.warning(self, "Connection Failed", f"Failed to connect: {message}")
            self.status_bar.showMessage("Connection failed")
    
    def disconnect_phone(self):
        """Disconnect from phone"""
        if self.update_thread:
            self.update_thread.stop()
            self.update_thread.wait()
        
        self.adb_manager.disconnect()
        
        self.status_label.setText("Status: Disconnected")
        self.status_label.setStyleSheet("color: red; font-weight: bold;")
        self.connect_btn.setEnabled(True)
        self.disconnect_btn.setEnabled(False)
        self.battery_label.setText("Battery: N/A")
        self.status_bar.showMessage("Disconnected")
        
        QMessageBox.information(self, "Disconnected", "Phone disconnected")
    
    @pyqtSlot(list)
    def update_notifications_list(self, notifications):
        """Update notifications list"""
        self.notification_list.clear()
        for notif in notifications:
            title = notif.get('title', 'No title')
            text = notif.get('text', '')
            package = notif.get('package', 'Unknown')
            
            item_text = f"{package}\n{title}\n{text}"
            self.notification_list.addItem(item_text)
    
    @pyqtSlot(list)
    def update_messages_list(self, messages):
        """Update messages list"""
        self.message_list.clear()
        for msg in messages:
            sender = msg.get('sender', 'Unknown')
            body = msg.get('body', '')
            date = msg.get('date', '')
            
            item_text = f"From: {sender} ({date})\n{body}"
            self.message_list.addItem(item_text)
    
    @pyqtSlot(str)
    def update_battery(self, battery):
        """Update battery info"""
        self.battery_label.setText(f"Battery: {battery}")
    
    def refresh_messages(self):
        """Manually refresh messages"""
        if self.adb_manager.connected:
            messages = self.adb_manager.get_sms_messages()
            self.update_messages_list(messages)
            self.status_bar.showMessage("Messages refreshed", 2000)
    
    def refresh_notifications(self):
        """Manually refresh notifications"""
        if self.adb_manager.connected:
            notifications = self.adb_manager.get_notifications()
            self.update_notifications_list(notifications)
            self.status_bar.showMessage("Notifications refreshed", 2000)
    
    def send_sms(self):
        """Send SMS message"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        number = self.sms_number_input.text()
        message = self.sms_message_input.toPlainText()
        
        if not number or not message:
            QMessageBox.warning(self, "Error", "Please enter number and message")
            return
        
        success, result = self.adb_manager.send_sms(number, message)
        
        if success:
            QMessageBox.information(self, "Success", "Message sent!")
            self.sms_message_input.clear()
            self.status_bar.showMessage("SMS sent", 3000)
        else:
            QMessageBox.warning(self, "Error", f"Failed to send: {result}")
    
    def make_call(self):
        """Make phone call"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        number = self.call_number_input.text()
        
        if not number:
            QMessageBox.warning(self, "Error", "Please enter phone number")
            return
        
        success, result = self.adb_manager.make_call(number)
        
        if success:
            self.status_bar.showMessage(f"Calling {number}...", 5000)
        else:
            QMessageBox.warning(self, "Error", f"Failed to call: {result}")
    
    def answer_call(self):
        """Answer incoming call"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        if self.adb_manager.answer_call():
            self.status_bar.showMessage("Call answered", 3000)
    
    def end_call(self):
        """End active call"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        if self.adb_manager.end_call():
            self.status_bar.showMessage("Call ended", 3000)
    
    def add_to_dial(self, digit):
        """Add digit to dial number"""
        current = self.call_number_input.text()
        self.call_number_input.setText(current + digit)
    
    def open_app(self, package):
        """Open app on phone"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        if self.adb_manager.open_app(package):
            self.status_bar.showMessage(f"Opening {package}...", 3000)
    
    def send_text_input(self):
        """Send text input to phone"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        text = self.input_text_field.text()
        if text:
            if self.adb_manager.input_text(text):
                self.input_text_field.clear()
                self.status_bar.showMessage("Text sent", 2000)
    
    def send_keyevent(self, keycode):
        """Send keyevent to phone"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        if self.adb_manager.device:
            self.adb_manager.device.shell(f'input keyevent {keycode}')
            self.status_bar.showMessage(f"Sent keycode {keycode}", 2000)
    
    def take_screenshot(self):
        """Take screenshot"""
        if not self.adb_manager.connected:
            QMessageBox.warning(self, "Error", "Phone not connected")
            return
        
        screenshot = self.adb_manager.screenshot()
        
        if screenshot:
            # Save screenshot
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            filepath = os.path.join(os.path.expanduser("~"), "Desktop", filename)
            
            with open(filepath, 'wb') as f:
                f.write(screenshot)
            
            QMessageBox.information(self, "Screenshot", f"Screenshot saved to:\n{filepath}")
            self.status_bar.showMessage(f"Screenshot saved: {filename}", 5000)
    
    def closeEvent(self, event):
        """Handle window close"""
        if self.update_thread:
            self.update_thread.stop()
            self.update_thread.wait()
        
        event.accept()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Phone Controller")
    
    window = PhoneControllerApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
