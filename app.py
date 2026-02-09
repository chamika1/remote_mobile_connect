"""
Phone Controller - Web Interface
Control your Android phone via WiFi from any browser
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import subprocess
import json
import time
import os
from datetime import datetime
from threading import Thread, Lock
import base64

app = Flask(__name__)
CORS(app)

class ADBController:
    """ADB Controller with subprocess"""
    
    def __init__(self):
        self.device_id = None
        self.connected = False
        self.lock = Lock()
        self.adb_path = self._find_adb()
        
    def _find_adb(self):
        """Find ADB executable"""
        import shutil
        adb = shutil.which('adb')
        if adb:
            return adb
        # Try common locations
        common_paths = [
            'C:\\platform-tools\\adb.exe',
            'C:\\Android\\platform-tools\\adb.exe',
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Android', 'Sdk', 'platform-tools', 'adb.exe'),
        ]
        for path in common_paths:
            if os.path.exists(path):
                return path
        return 'adb'  # Fallback to hoping it's in PATH
        
    def check_adb(self):
        """Check if ADB is available"""
        try:
            result = subprocess.run(
                [self.adb_path, 'version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def run_adb(self, command, timeout=10):
        """Run ADB command"""
        try:
            if self.device_id:
                cmd = [self.adb_path, '-s', self.device_id] + command
            else:
                cmd = [self.adb_path] + command
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',  # Replace invalid characters instead of crashing
                timeout=timeout
            )
            return result
        except Exception as e:
            print(f"ADB Error: {e}")
            return None
    
    def connect(self, ip_address, port=5555):
        """Connect to device via WiFi"""
        try:
            result = subprocess.run(
                [self.adb_path, 'connect', f'{ip_address}:{port}'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if "connected" in result.stdout.lower():
                self.device_id = f'{ip_address}:{port}'
                self.connected = True
                return True, "Connected successfully!"
            return False, result.stdout
        except Exception as e:
            return False, str(e)
    
    def disconnect(self):
        """Disconnect device"""
        try:
            subprocess.run([self.adb_path, 'disconnect'], capture_output=True)
            self.device_id = None
            self.connected = False
            return True
        except:
            return False
    
    def get_devices(self):
        """Get connected devices"""
        try:
            result = self.run_adb(['devices', '-l'])
            if result and result.returncode == 0:
                lines = result.stdout.strip().split('\n')[1:]
                devices = []
                for line in lines:
                    if line.strip() and '\t' in line:
                        parts = line.split()
                        if len(parts) >= 2:
                            device_info = {
                                'id': parts[0],
                                'status': parts[1]
                            }
                            # Parse additional info (model, product)
                            for part in parts[2:]:
                                if ':' in part:
                                    key, value = part.split(':', 1)
                                    device_info[key] = value
                            devices.append(device_info)
                return devices
            return []
        except:
            return []
    
    def scan_network_devices(self):
        """Scan for devices on common ADB WiFi port"""
        devices = []
        try:
            # Get current connected devices
            connected = self.get_devices()
            for dev in connected:
                if ':' in dev['id']:  # WiFi device
                    devices.append({
                        'ip': dev['id'].split(':')[0],
                        'port': dev['id'].split(':')[1] if ':' in dev['id'] else '5555',
                        'status': 'connected',
                        'name': dev.get('model', 'Unknown Device')
                    })
            return devices
        except:
            return []
    
    def get_device_info(self):
        """Get detailed device information"""
        if not self.connected:
            return {}
        
        try:
            info = {}
            
            # Basic device info
            info['manufacturer'] = self.shell('getprop ro.product.manufacturer').strip()
            info['model'] = self.shell('getprop ro.product.model').strip()
            info['brand'] = self.shell('getprop ro.product.brand').strip()
            info['device'] = self.shell('getprop ro.product.device').strip()
            
            # Android version
            info['android_version'] = self.shell('getprop ro.build.version.release').strip()
            info['sdk_version'] = self.shell('getprop ro.build.version.sdk').strip()
            
            # Build info
            info['build_id'] = self.shell('getprop ro.build.id').strip()
            info['build_number'] = self.shell('getprop ro.build.display.id').strip()
            
            # Hardware info
            info['board'] = self.shell('getprop ro.product.board').strip()
            info['hardware'] = self.shell('getprop ro.hardware').strip()
            
            # SIM info (if available)
            try:
                sim_state = self.shell('getprop gsm.sim.state').strip()
                info['sim_state'] = sim_state if sim_state else 'Unknown'
                
                sim_operator = self.shell('getprop gsm.operator.alpha').strip()
                info['sim_operator'] = sim_operator if sim_operator else 'Unknown'
                
                # Phone number (may not work on all devices)
                phone_number = self.shell('service call iphonesubinfo 13').strip()
                info['phone_number'] = 'Protected' if phone_number else 'Unknown'
                
                # IMEI (requires permission)
                imei = self.shell('service call iphonesubinfo 1').strip()
                info['imei'] = 'Protected' if imei else 'Unknown'
            except:
                info['sim_state'] = 'Unknown'
                info['sim_operator'] = 'Unknown'
                info['phone_number'] = 'Unknown'
                info['imei'] = 'Unknown'
            
            # Screen info
            screen_density = self.shell('wm density').strip()
            info['screen_density'] = screen_density.replace('Physical density: ', '') if 'Physical' in screen_density else 'Unknown'
            
            screen_size = self.shell('wm size').strip()
            info['screen_size'] = screen_size.replace('Physical size: ', '') if 'Physical' in screen_size else 'Unknown'
            
            # Storage info
            storage = self.shell('df /data').strip().split('\n')
            if len(storage) > 1:
                parts = storage[1].split()
                if len(parts) >= 4:
                    info['storage_total'] = parts[1]
                    info['storage_used'] = parts[2]
                    info['storage_free'] = parts[3]
            
            # RAM info
            meminfo = self.shell('cat /proc/meminfo | grep MemTotal').strip()
            if meminfo:
                info['ram_total'] = meminfo.split(':')[1].strip() if ':' in meminfo else 'Unknown'
            
            # CPU info
            cpu_info = self.shell('cat /proc/cpuinfo | grep "model name"').strip()
            if cpu_info:
                info['cpu'] = cpu_info.split(':')[1].strip() if ':' in cpu_info else 'Unknown'
            else:
                info['cpu'] = self.shell('getprop ro.product.cpu.abi').strip()
            
            return info
        except Exception as e:
            print(f"Error getting device info: {e}")
            return {}
    
    def shell(self, command):
        """Execute shell command"""
        result = self.run_adb(['shell', command])
        if result:
            return result.stdout
        return ""
    
    def get_battery(self):
        """Get battery info"""
        try:
            result = self.shell('dumpsys battery')
            level = None
            status = "Unknown"
            
            for line in result.split('\n'):
                if 'level:' in line:
                    level = line.split(':')[1].strip()
                elif 'status:' in line:
                    status_code = line.split(':')[1].strip()
                    status_map = {'2': 'Charging', '3': 'Discharging', '5': 'Full'}
                    status = status_map.get(status_code, 'Unknown')
            
            return {
                'level': level,
                'status': status
            }
        except:
            return {'level': 'N/A', 'status': 'Unknown'}
    
    def get_sms(self, limit=50):
        """Get SMS messages"""
        try:
            result = self.shell('content query --uri content://sms/inbox --projection address,body,date --sort "date DESC"')
            
            if not result or result.strip() == "":
                return []
                
            messages = []
            
            lines = result.strip().split('\n')
            for line in lines:
                if 'Row:' in line:
                    msg = {}
                    parts = line.split(', ')
                    for part in parts:
                        if 'address=' in part:
                            msg['sender'] = part.split('=', 1)[1].strip()
                        elif 'body=' in part:
                            msg['body'] = part.split('=', 1)[1].strip()
                        elif 'date=' in part:
                            try:
                                timestamp = int(part.split('=')[1].strip())
                                msg['date'] = datetime.fromtimestamp(timestamp/1000).strftime('%Y-%m-%d %H:%M')
                            except:
                                msg['date'] = 'Unknown'
                    
                    if msg:
                        messages.append(msg)
                        if len(messages) >= limit:
                            break
            
            return messages
        except Exception as e:
            print(f"SMS Error: {e}")
            return []
    
    def send_sms(self, number, message):
        """Send SMS"""
        try:
            # Escape message
            message = message.replace('"', '\\"')
            cmd = f'am start -a android.intent.action.SENDTO -d sms:{number} --es sms_body "{message}" --ez exit_on_sent true'
            self.shell(cmd)
            
            time.sleep(1)
            self.shell('input keyevent 22')  # Navigate
            self.shell('input keyevent 66')  # Send
            
            return True, "Message sent"
        except Exception as e:
            return False, str(e)
    
    def make_call(self, number):
        """Make phone call"""
        try:
            self.shell(f'am start -a android.intent.action.CALL -d tel:{number}')
            return True, f"Calling {number}"
        except Exception as e:
            return False, str(e)
    
    def answer_call(self):
        """Answer call"""
        try:
            self.shell('input keyevent 5')  # KEYCODE_CALL
            return True
        except:
            return False
    
    def end_call(self):
        """End call"""
        try:
            self.shell('input keyevent 6')  # KEYCODE_ENDCALL
            return True
        except:
            return False
    
    def get_notifications(self):
        """Get notifications"""
        try:
            result = self.shell('dumpsys notification')
            notifications = []
            
            lines = result.split('\n')
            current = {}
            
            for line in lines:
                if 'NotificationRecord' in line:
                    if current:
                        notifications.append(current)
                    current = {}
                elif 'pkg=' in line and current is not None:
                    try:
                        pkg = line.split('pkg=')[1].split()[0]
                        current['package'] = pkg
                    except:
                        pass
                elif 'android.title=' in line and current is not None:
                    try:
                        title = line.split('android.title=')[1].strip()
                        current['title'] = title
                    except:
                        pass
                elif 'android.text=' in line and current is not None:
                    try:
                        text = line.split('android.text=')[1].strip()
                        current['text'] = text
                    except:
                        pass
                
                if len(notifications) >= 20:
                    break
            
            return notifications[:20]
        except:
            return []
    
    def get_whatsapp_notifications(self, limit=50):
        """Get WhatsApp messages from notifications"""
        try:
            all_notifs = self.get_notifications(limit=200)
            whatsapp_msgs = []
            
            for notif in all_notifs:
                if 'whatsapp' in notif.get('package', '').lower():
                    whatsapp_msgs.append({
                        'sender': notif.get('title', 'WhatsApp'),
                        'message': notif.get('text', ''),
                        'time': notif.get('time', 'Unknown')
                    })
                    if len(whatsapp_msgs) >= limit:
                        break
            
            print(f"WhatsApp: Found {len(whatsapp_msgs)} messages")
            return whatsapp_msgs
        except Exception as e:
            print(f"WhatsApp Error: {e}")
            return []
    
    def open_app(self, package):
        """Open app"""
        try:
            self.shell(f'monkey -p {package} -c android.intent.category.LAUNCHER 1')
            return True
        except:
            return False
    
    def input_text(self, text):
        """Input text"""
        try:
            text = text.replace(' ', '%s')
            text = text.replace("'", "")
            self.shell(f'input text "{text}"')
            return True
        except:
            return False
    
    def send_keyevent(self, keycode):
        """Send keyevent"""
        try:
            self.shell(f'input keyevent {keycode}')
            return True
        except:
            return False
    
    def screenshot(self):
        """Take screenshot"""
        try:
            # Take screenshot
            self.shell('screencap -p /sdcard/screenshot.png')
            time.sleep(0.5)
            
            # Pull screenshot
            result = self.run_adb(['pull', '/sdcard/screenshot.png', 'screenshot.png'])
            
            if result and result.returncode == 0:
                # Delete from device
                self.shell('rm /sdcard/screenshot.png')
                return True
            return False
        except:
            return False
    
    def get_contacts(self, limit=500):
        """Get all contacts"""
        try:
            # Method 1: Try using content provider directly
            result = self.shell('content query --uri content://com.android.contacts/data/phones --projection display_name:data1')
            
            contacts = []
            
            if result and result.strip() and "No result found" not in result:
                lines = result.strip().split('\n')
                for line in lines:
                    if 'Row:' in line:
                        contact = {}
                        # Parse the row
                        if 'display_name=' in line:
                            name_part = line.split('display_name=')[1].split(',')[0].strip()
                            contact['name'] = name_part
                        if 'data1=' in line:
                            number_part = line.split('data1=')[1].split(',')[0].strip()
                            contact['number'] = number_part
                        
                        if contact.get('name') and contact.get('name') != 'NULL':
                            contacts.append(contact)
                            if len(contacts) >= limit:
                                break
            
            # Method 2: If that didn't work, try dumping contacts database
            if len(contacts) == 0:
                result = self.shell('content query --uri content://contacts/phones')
                if result and result.strip():
                    lines = result.strip().split('\n')
                    for line in lines:
                        if 'name=' in line and 'number=' in line:
                            contact = {}
                            for part in line.split(', '):
                                if 'name=' in part:
                                    contact['name'] = part.split('=', 1)[1].strip()
                                elif 'number=' in part:
                                    contact['number'] = part.split('=', 1)[1].strip()
                            
                            if contact.get('name') and contact.get('name') != 'NULL':
                                contacts.append(contact)
                                if len(contacts) >= limit:
                                    break
            
            print(f"Contacts: Found {len(contacts)} contacts")
            return contacts
        except Exception as e:
            print(f"Contacts Error: {e}")
            return []
    
    def export_contacts_csv(self):
        """Export contacts as CSV"""
        try:
            contacts = self.get_contacts()
            
            if not contacts:
                return None
            
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=['name', 'number'])
            writer.writeheader()
            writer.writerows(contacts)
            
            return output.getvalue()
        except Exception as e:
            print(f"Export Error: {e}")
            return None


    def get_call_history(self, limit=50):
        """Get call history"""
        try:
            result = self.shell('content query --uri content://call_log/calls --projection number,date,duration,type --sort "date DESC"')
            
            if not result or result.strip() == "":
                print("Call history: No data returned")
                return []
            
            calls = []
            lines = result.strip().split('\n')
            
            for line in lines:
                if 'Row:' in line:
                    call = {}
                    parts = line.split(', ')
                    for part in parts:
                        if 'number=' in part:
                            call['number'] = part.split('=', 1)[1].strip() if '=' in part else 'Unknown'
                        elif 'date=' in part:
                            try:
                                timestamp = int(part.split('=')[1].strip())
                                call['date'] = datetime.fromtimestamp(timestamp/1000).strftime('%Y-%m-%d %H:%M')
                            except:
                                call['date'] = 'Unknown'
                        elif 'duration=' in part:
                            try:
                                duration = int(part.split('=')[1].strip())
                                mins = duration // 60
                                secs = duration % 60
                                call['duration'] = f"{mins}m {secs}s" if mins > 0 else f"{secs}s"
                            except:
                                call['duration'] = 'Unknown'
                        elif 'type=' in part:
                            call_type = part.split('=')[1].strip()
                            type_map = {'1': 'Incoming', '2': 'Outgoing', '3': 'Missed', '4': 'Voicemail', '5': 'Rejected', '6': 'Blocked'}
                            call['type'] = type_map.get(call_type, 'Unknown')
                    
                    if call and call.get('number'):
                        calls.append(call)
                        if len(calls) >= limit:
                            break
            
            print(f"Call history: Found {len(calls)} calls")
            return calls
        except Exception as e:
            print(f"Call history Error: {e}")
            return []


    def get_gallery_photos(self, limit=50):
        """Get gallery photos list"""
        try:
            # Find images in DCIM (Camera photos)
            result = self.shell('ls -lt /sdcard/DCIM/Camera/*.jpg /sdcard/DCIM/Camera/*.png 2>/dev/null | head -n ' + str(limit))
            
            if not result or result.strip() == "":
                # Try Pictures folder
                result = self.shell('ls -lt /sdcard/Pictures/*.jpg /sdcard/Pictures/*.png 2>/dev/null | head -n ' + str(limit))
            
            if not result or result.strip() == "":
                print("Gallery: No photos found")
                return []
            
            photos = []
            lines = result.strip().split('\n')
            
            for line in lines:
                if line.strip() and ('.jpg' in line.lower() or '.png' in line.lower()):
                    # Parse ls output: permissions links owner group size date time filename
                    parts = line.split()
                    if len(parts) >= 8:
                        filename = ' '.join(parts[7:])  # Filename might have spaces
                        size = parts[4]
                        date_str = f"{parts[5]} {parts[6]}"
                        
                        photos.append({
                            'path': filename,
                            'name': filename.split('/')[-1],
                            'size': size,
                            'date': date_str
                        })
            
            print(f"Gallery: Found {len(photos)} photos")
            return photos
        except Exception as e:
            print(f"Gallery Error: {e}")
            return []
    
    def download_photo(self, photo_path):
        """Download a photo from phone"""
        try:
            import tempfile
            import os
            
            # Create temp file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            temp_path = temp_file.name
            temp_file.close()
            
            # Pull photo from phone
            result = self.run_adb(['pull', photo_path, temp_path])
            
            if result and result.returncode == 0 and os.path.exists(temp_path):
                return temp_path
            return None
        except Exception as e:
            print(f"Download photo error: {e}")
            return None


    def open_camera(self):
        """Open camera app"""
        try:
            # Open default camera app
            self.shell('am start -a android.media.action.IMAGE_CAPTURE')
            return True
        except:
            return False
    
    def capture_camera_photo(self):
        """Capture photo using camera (via screenshot)"""
        try:
            # Screenshot captures whatever is on screen including camera preview
            return self.screenshot()
        except:
            return False
    
    def get_camera_stream(self):
        """Get camera preview (via screenshot streaming)"""
        try:
            success = self.screenshot()
            if success:
                import os
                if os.path.exists('screenshot.png'):
                    with open('screenshot.png', 'rb') as f:
                        return f.read()
            return None
        except:
            return None



# Global ADB controller
adb = ADBController()


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/api/status')
def status():
    """Get connection status"""
    return jsonify({
        'connected': adb.connected,
        'device_id': adb.device_id,
        'adb_available': adb.check_adb()
    })


@app.route('/api/connect', methods=['POST'])
def connect():
    """Connect to device"""
    data = request.json
    ip = data.get('ip')
    port = data.get('port', 5555)
    
    success, message = adb.connect(ip, port)
    return jsonify({
        'success': success,
        'message': message
    })


@app.route('/api/disconnect', methods=['POST'])
def disconnect():
    """Disconnect device"""
    success = adb.disconnect()
    return jsonify({
        'success': success
    })


@app.route('/api/devices')
def get_devices():
    """Get available devices"""
    devices = adb.get_devices()
    return jsonify(devices)


@app.route('/api/devices/scan')
def scan_devices():
    """Scan for WiFi devices"""
    devices = adb.scan_network_devices()
    return jsonify(devices)


@app.route('/api/device/info')
def device_info():
    """Get detailed device information"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    info = adb.get_device_info()
    return jsonify(info)



@app.route('/api/battery')
def battery():
    """Get battery info"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    return jsonify(adb.get_battery())


@app.route('/api/sms')
def sms():
    """Get SMS messages"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    return jsonify(adb.get_sms())


@app.route('/api/sms/send', methods=['POST'])
def send_sms():
    """Send SMS"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    data = request.json
    number = data.get('number')
    message = data.get('message')
    
    success, result = adb.send_sms(number, message)
    return jsonify({
        'success': success,
        'message': result
    })


@app.route('/api/call', methods=['POST'])
def call():
    """Make call"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    data = request.json
    number = data.get('number')
    
    success, result = adb.make_call(number)
    return jsonify({
        'success': success,
        'message': result
    })


@app.route('/api/call/answer', methods=['POST'])
def answer():
    """Answer call"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    success = adb.answer_call()
    return jsonify({'success': success})


@app.route('/api/call/end', methods=['POST'])
def end():
    """End call"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    success = adb.end_call()
    return jsonify({'success': success})


@app.route('/api/notifications')
def notifications():
    """Get notifications"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    return jsonify(adb.get_notifications())


@app.route('/api/app/open', methods=['POST'])
def open_app():
    """Open app"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    data = request.json
    package = data.get('package')
    
    success = adb.open_app(package)
    return jsonify({'success': success})


@app.route('/api/input/text', methods=['POST'])
def input_text():
    """Input text"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    data = request.json
    text = data.get('text')
    
    success = adb.input_text(text)
    return jsonify({'success': success})


@app.route('/api/input/keyevent', methods=['POST'])
def keyevent():
    """Send keyevent"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    data = request.json
    code = data.get('code')
    
    success = adb.send_keyevent(code)
    return jsonify({'success': success})


@app.route('/api/screenshot', methods=['POST'])
def screenshot():
    """Take screenshot"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    success = adb.screenshot()
    if success:
        return send_file('screenshot.png', mimetype='image/png')
    else:
        return jsonify({'error': 'Failed to take screenshot'}), 500


@app.route('/api/contacts')
def get_contacts():
    """Get contacts"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    contacts = adb.get_contacts()
    return jsonify(contacts)


@app.route('/api/contacts/export')
def export_contacts():
    """Export contacts as CSV"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    csv_data = adb.export_contacts_csv()
    
    if csv_data:
        from io import BytesIO
        output = BytesIO()
        output.write(csv_data.encode('utf-8'))
        output.seek(0)
        
        return send_file(
            output,
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'contacts_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    else:
        return jsonify({'error': 'No contacts found or export failed'}), 500


@app.route('/api/calls/history')
def get_call_history():
    """Get call history"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    calls = adb.get_call_history()
    return jsonify(calls)



@app.route('/api/gallery/photos')
def get_gallery_photos():
    """Get gallery photos"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    photos = adb.get_gallery_photos()
    return jsonify(photos)


@app.route('/api/gallery/download')
def download_gallery_photo():
    """Download a photo"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    photo_path = request.args.get('path')
    if not photo_path:
        return jsonify({'error': 'No photo path provided'}), 400
    
    temp_path = adb.download_photo(photo_path)
    
    if temp_path:
        import os
        photo_name = photo_path.split('/')[-1]
        return send_file(temp_path, mimetype='image/jpeg', as_attachment=True, download_name=photo_name)
    else:
        return jsonify({'error': 'Failed to download photo'}), 500


@app.route('/api/camera/open', methods=['POST'])
def open_camera():
    """Open camera app"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    success = adb.open_camera()
    return jsonify({'success': success})


@app.route('/api/camera/capture', methods=['POST'])
def capture_camera():
    """Capture photo from camera"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    success = adb.capture_camera_photo()
    if success:
        return send_file('screenshot.png', mimetype='image/png', as_attachment=True, download_name=f'camera_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
    else:
        return jsonify({'error': 'Failed to capture'}), 500


@app.route('/api/camera/preview')
def camera_preview():
    """Get camera preview"""
    if not adb.connected:
        return jsonify({'error': 'Not connected'}), 400
    
    image_data = adb.get_camera_stream()
    if image_data:
        from io import BytesIO
        return send_file(BytesIO(image_data), mimetype='image/png')
    else:
        return jsonify({'error': 'No preview available'}), 500






if __name__ == '__main__':
    print("=" * 50)
    print("  Phone Controller - Web Interface")
    print("=" * 50)
    print("\n📱 Starting server...")
    print("\n🌐 Open your browser and go to:")
    print("   http://localhost:5000")
    print("\n⚠️  Make sure ADB is installed and in PATH")
    print("\nPress Ctrl+C to stop\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
