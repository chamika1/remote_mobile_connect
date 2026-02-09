// Phone Controller - JavaScript

let connected = false;
let updateInterval = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    checkStatus();
    setInterval(checkStatus, 5000);  // Check status every 5 seconds
});

// Check connection status
async function checkStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();

        connected = data.connected;
        updateConnectionUI(data);

        if (connected && !updateInterval) {
            startAutoUpdate();
        } else if (!connected && updateInterval) {
            stopAutoUpdate();
        }
    } catch (error) {
        console.error('Status check failed:', error);
    }
}

// Update connection UI
function updateConnectionUI(data) {
    const statusEl = document.getElementById('connection-status');
    const connectBtn = document.getElementById('connect-btn');
    const disconnectBtn = document.getElementById('disconnect-btn');

    if (data.connected) {
        statusEl.textContent = `Connected (${data.device_id})`;
        statusEl.className = 'status-value connected';
        connectBtn.style.display = 'none';
        disconnectBtn.style.display = 'block';
    } else {
        statusEl.textContent = 'Disconnected';
        statusEl.className = 'status-value disconnected';
        connectBtn.style.display = 'block';
        disconnectBtn.style.display = 'none';
    }
}

// Start auto-update
function startAutoUpdate() {
    updateInterval = setInterval(async () => {
        if (connected) {
            await updateBattery();

            // Update current tab data
            const activeTab = document.querySelector('.tab.active').textContent.trim().toLowerCase();

            if (activeTab.includes('messages')) {
                await refreshMessages();
            } else if (activeTab.includes('notifications')) {
                await refreshNotifications();
            }
        }
    }, 5000);
}

// Stop auto-update
function stopAutoUpdate() {
    if (updateInterval) {
        clearInterval(updateInterval);
        updateInterval = null;
    }
}

// Update battery
async function updateBattery() {
    try {
        const response = await fetch('/api/battery');
        const data = await response.json();

        const batteryEl = document.getElementById('battery-status');
        if (data.level) {
            batteryEl.textContent = `${data.level}% (${data.status})`;
        }
    } catch (error) {
        console.error('Battery update failed:', error);
    }
}

// Show connect dialog
function showConnectDialog() {
    const modal = document.getElementById('connect-modal');
    modal.classList.add('active');
}

// Close connect dialog
function closeConnectDialog() {
    const modal = document.getElementById('connect-modal');
    modal.classList.remove('active');
}

// Connect to phone
async function connectPhone() {
    const ip = document.getElementById('ip-input').value.trim();
    const port = document.getElementById('port-input').value;

    if (!ip) {
        showToast('Please enter IP address', 'error');
        return;
    }

    try {
        const response = await fetch('/api/connect', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ip, port: parseInt(port) })
        });

        const data = await response.json();

        if (data.success) {
            showToast('Connected successfully!', 'success');
            closeConnectDialog();
            connected = true;
            await checkStatus();
            await refreshAll();
        } else {
            showToast(`Connection failed: ${data.message}`, 'error');
        }
    } catch (error) {
        showToast('Connection error: ' + error.message, 'error');
    }
}

// Disconnect
async function disconnect() {
    try {
        const response = await fetch('/api/disconnect', {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            showToast('Disconnected', 'success');
            connected = false;
            await checkStatus();
            document.getElementById('battery-status').textContent = 'N/A';
        }
    } catch (error) {
        showToast('Disconnect error: ' + error.message, 'error');
    }
}

// Show tab
function showTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });
    event.target.closest('.tab').classList.add('active');

    // Update tab panels
    document.querySelectorAll('.tab-panel').forEach(panel => {
        panel.classList.remove('active');
    });
    document.getElementById(`${tabName}-panel`).classList.add('active');

    // Load data for the tab
    if (connected) {
        if (tabName === 'messages') {
            refreshMessages();
        } else if (tabName === 'calls') {
            refreshCallHistory();
        } else if (tabName === 'contacts') {
            refreshContacts();
        } else if (tabName === 'gallery') {
            refreshGallery();
        } else if (tabName === 'notifications') {
            refreshNotifications();
        } else if (tabName === 'info') {
            refreshDeviceInfo();
        }
    }
}

// Refresh messages
async function refreshMessages() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/sms');
        const messages = await response.json();

        const listEl = document.getElementById('message-list');

        if (messages.length === 0) {
            listEl.innerHTML = '<div class="empty-state"><p>No messages found</p></div>';
            return;
        }

        listEl.innerHTML = messages.map(msg => `
            <div class="message-item">
                <div class="message-sender">${escapeHtml(msg.sender || 'Unknown')}</div>
                <div class="message-date">${msg.date || 'Unknown date'}</div>
                <div class="message-body">${escapeHtml(msg.body || '')}</div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Failed to load messages:', error);
        showToast('Failed to load messages', 'error');
    }
}

// Send SMS
async function sendSMS() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    const number = document.getElementById('sms-number').value.trim();
    const message = document.getElementById('sms-message').value.trim();

    if (!number || !message) {
        showToast('Please enter number and message', 'error');
        return;
    }

    try {
        const response = await fetch('/api/sms/send', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ number, message })
        });

        const data = await response.json();

        if (data.success) {
            showToast('Message sent!', 'success');
            document.getElementById('sms-message').value = '';
            setTimeout(refreshMessages, 2000);
        } else {
            showToast('Failed to send message', 'error');
        }
    } catch (error) {
        showToast('Error sending message: ' + error.message, 'error');
    }
}

// Make call
async function makeCall() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    const number = document.getElementById('call-number').value.trim();

    if (!number) {
        showToast('Please enter phone number', 'error');
        return;
    }

    try {
        const response = await fetch('/api/call', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ number })
        });

        const data = await response.json();

        if (data.success) {
            showToast(data.message, 'success');
        } else {
            showToast('Failed to make call', 'error');
        }
    } catch (error) {
        showToast('Error making call: ' + error.message, 'error');
    }
}

// Answer call
async function answerCall() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/call/answer', {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            showToast('Call answered', 'success');
        }
    } catch (error) {
        showToast('Error answering call: ' + error.message, 'error');
    }
}

// End call
async function endCall() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/call/end', {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            showToast('Call ended', 'success');
        }
    } catch (error) {
        showToast('Error ending call: ' + error.message, 'error');
    }
}

// Add to dial number
function addToDialNumber(digit) {
    const input = document.getElementById('call-number');
    input.value += digit;
    input.focus();
}

// Refresh notifications
async function refreshNotifications() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/notifications');
        const notifications = await response.json();

        const listEl = document.getElementById('notification-list');

        if (notifications.length === 0) {
            listEl.innerHTML = '<div class="empty-state"><p>No notifications</p></div>';
            return;
        }

        listEl.innerHTML = notifications.map(notif => `
            <div class="notification-item">
                <div class="notif-package">${escapeHtml(notif.package || 'Unknown App')}</div>
                <div class="notif-title">${escapeHtml(notif.title || 'No title')}</div>
                <div class="notif-text">${escapeHtml(notif.text || '')}</div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Failed to load notifications:', error);
        showToast('Failed to load notifications', 'error');
    }
}

// Open app
async function openApp(packageName) {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/app/open', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ package: packageName })
        });

        const data = await response.json();

        if (data.success) {
            showToast(`Opening ${packageName.split('.').pop()}...`, 'success');
        } else {
            showToast('Failed to open app', 'error');
        }
    } catch (error) {
        showToast('Error opening app: ' + error.message, 'error');
    }
}

// Send text input
async function sendText() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    const text = document.getElementById('text-input').value;

    if (!text) {
        showToast('Please enter text', 'error');
        return;
    }

    try {
        const response = await fetch('/api/input/text', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        const data = await response.json();

        if (data.success) {
            showToast('Text sent', 'success');
            document.getElementById('text-input').value = '';
        }
    } catch (error) {
        showToast('Error sending text: ' + error.message, 'error');
    }
}

// Send key event
async function sendKey(code) {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/input/keyevent', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code })
        });

        const data = await response.json();

        if (data.success) {
            const keyNames = { 3: 'Home', 4: 'Back', 187: 'Recent' };
            showToast(`${keyNames[code] || 'Key'} pressed`, 'success');
        }
    } catch (error) {
        showToast('Error sending key: ' + error.message, 'error');
    }
}

// Take screenshot
async function takeScreenshot() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    showToast('Taking screenshot...', 'success');

    try {
        const response = await fetch('/api/screenshot', {
            method: 'POST'
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);

            // Download the screenshot
            const a = document.createElement('a');
            a.href = url;
            a.download = `screenshot_${Date.now()}.png`;
            a.click();

            showToast('Screenshot saved!', 'success');
        } else {
            showToast('Failed to take screenshot', 'error');
        }
    } catch (error) {
        showToast('Error taking screenshot: ' + error.message, 'error');
    }
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast show ${type}`;

    setTimeout(() => {
        toast.className = 'toast';
    }, 3000);
}

// Refresh all data
async function refreshAll() {
    if (connected) {
        await updateBattery();
        await refreshMessages();
        await refreshNotifications();
    }
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Handle Enter key in inputs
document.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        const target = e.target;

        if (target.id === 'ip-input' || target.id === 'port-input') {
            connectPhone();
        } else if (target.id === 'sms-message') {
            sendSMS();
        } else if (target.id === 'call-number') {
            makeCall();
        } else if (target.id === 'text-input') {
            sendText();
        }
    }
});

// Scan for available devices
async function scanDevices() {
    showToast('Scanning for devices...', 'success');

    try {
        const response = await fetch('/api/devices');
        const devices = await response.json();

        const listEl = document.getElementById('device-list');

        if (devices.length === 0) {
            listEl.innerHTML = '<div class="empty-state"><p>No devices found. Make sure phone is connected via WiFi.</p></div>';
            return;
        }

        listEl.innerHTML = devices.map(dev => `
            <div class="device-card" onclick="selectDevice('${dev.id}')">
                <div class="device-card-name">${dev.model || dev.product || 'Android Device'}</div>
                <div class="device-card-ip">${dev.id} - ${dev.status}</div>
            </div>
        `).join('');

        showToast(`Found ${devices.length} device(s)`, 'success');
    } catch (error) {
        showToast('Error scanning devices: ' + error.message, 'error');
    }
}

// Select device from list
function selectDevice(deviceId) {
    if (deviceId.includes(':')) {
        const [ip, port] = deviceId.split(':');
        document.getElementById('ip-input').value = ip;
        document.getElementById('port-input').value = port;
        showToast('Device selected. Click Connect to proceed.', 'success');
    }
}

// Refresh device info
async function refreshDeviceInfo() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    showToast('Loading device information...', 'success');

    try {
        const response = await fetch('/api/device/info');
        const info = await response.json();

        const contentEl = document.getElementById('device-info-content');

        if (Object.keys(info).length === 0) {
            contentEl.innerHTML = '<div class="empty-state"><p>No device information available</p></div>';
            return;
        }

        contentEl.innerHTML = `
            <div class="info-grid">
                <!-- Device Info -->
                <div class="info-section">
                    <h3>📱 Device Information</h3>
                    <div class="info-row">
                        <div class="info-label">Manufacturer</div>
                        <div class="info-value">${info.manufacturer || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Model</div>
                        <div class="info-value">${info.model || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Brand</div>
                        <div class="info-value">${info.brand || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Device</div>
                        <div class="info-value">${info.device || 'N/A'}</div>
                    </div>
                </div>

                <!-- System Info -->
                <div class="info-section">
                    <h3>⚙️ System Information</h3>
                    <div class="info-row">
                        <div class="info-label">Android Version</div>
                        <div class="info-value">${info.android_version || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">SDK Version</div>
                        <div class="info-value">${info.sdk_version || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Build ID</div>
                        <div class="info-value">${info.build_id || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Build Number</div>
                        <div class="info-value">${info.build_number || 'N/A'}</div>
                    </div>
                </div>

                <!-- SIM Info -->
                <div class="info-section">
                    <h3>📶 SIM & Network</h3>
                    <div class="info-row">
                        <div class="info-label">SIM State</div>
                        <div class="info-value">${info.sim_state || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Operator</div>
                        <div class="info-value">${info.sim_operator || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Phone Number</div>
                        <div class="info-value">${info.phone_number || 'Protected'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">IMEI</div>
                        <div class="info-value">${info.imei || 'Protected'}</div>
                    </div>
                </div>

                <!-- Hardware Info -->
                <div class="info-section">
                    <h3>💻 Hardware</h3>
                    <div class="info-row">
                        <div class="info-label">Board</div>
                        <div class="info-value">${info.board || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Hardware</div>
                        <div class="info-value">${info.hardware || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">CPU</div>
                        <div class="info-value">${info.cpu || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">RAM Total</div>
                        <div class="info-value">${info.ram_total || 'N/A'}</div>
                    </div>
                </div>

                <!-- Screen Info -->
                <div class="info-section">
                    <h3>🖥️ Display</h3>
                    <div class="info-row">
                        <div class="info-label">Screen Size</div>
                        <div class="info-value">${info.screen_size || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Screen Density</div>
                        <div class="info-value">${info.screen_density || 'N/A'}</div>
                    </div>
                </div>

                <!-- Storage Info -->
                <div class="info-section">
                    <h3>💾 Storage</h3>
                    <div class="info-row">
                        <div class="info-label">Total</div>
                        <div class="info-value">${info.storage_total || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Used</div>
                        <div class="info-value">${info.storage_used || 'N/A'}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">Free</div>
                        <div class="info-value">${info.storage_free || 'N/A'}</div>
                    </div>
                </div>
            </div>
        `;

        showToast('Device information loaded', 'success');
    } catch (error) {
        showToast('Error loading device info: ' + error.message, 'error');
    }
}

// Refresh contacts
async function refreshContacts() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/contacts');
        const contacts = await response.json();

        const listEl = document.getElementById('contact-list');

        if (contacts.length === 0) {
            listEl.innerHTML = '<div class="empty-state"><p>No contacts found</p></div>';
            return;
        }

        listEl.innerHTML = contacts.map(contact => `
            <div class="contact-item">
                <div>
                    <div class="contact-name">${escapeHtml(contact.name || 'Unknown')}</div>
                    <div class="contact-number">${escapeHtml(contact.number || 'No number')}</div>
                </div>
            </div>
        `).join('');

        showToast(`Loaded ${contacts.length} contacts`, 'success');
    } catch (error) {
        console.error('Failed to load contacts:', error);
        showToast('Failed to load contacts', 'error');
    }
}

// Export contacts as CSV
async function exportContacts() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    showToast('Exporting contacts...', 'success');

    try {
        const response = await fetch('/api/contacts/export');

        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);

            // Download the CSV
            const a = document.createElement('a');
            a.href = url;
            a.download = `contacts_${Date.now()}.csv`;
            a.click();

            showToast('Contacts exported successfully!', 'success');
        } else {
            showToast('Failed to export contacts', 'error');
        }
    } catch (error) {
        showToast('Error exporting contacts: ' + error.message, 'error');
    }
}

