// Camera Functions
let cameraPreviewInterval = null;

async function openCamera() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/camera/open', { method: 'POST' });
        const data = await response.json();

        if (data.success) {
            showToast('Camera app opened! Click "Start Preview" to see camera feed', 'success');
        } else {
            showToast('Failed to open camera', 'error');
        }
    } catch (error) {
        showToast('Error opening camera: ' + error.message, 'error');
    }
}

async function startCameraPreview() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    showToast('Starting camera preview...', 'success');

    const previewImg = document.getElementById('camera-preview-img');
    const placeholder = document.getElementById('camera-placeholder');

    previewImg.style.display = 'block';
    placeholder.style.display = 'none';

    // Start refreshing preview every 1 second
    cameraPreviewInterval = setInterval(async () => {
        try {
            const response = await fetch('/api/camera/preview');
            if (response.ok) {
                const blob = await response.blob();
                const url = URL.createObjectURL(blob);
                previewImg.src = url;
            }
        } catch (error) {
            console.error('Preview error:', error);
        }
    }, 1000);
}

function stopCameraPreview() {
    if (cameraPreviewInterval) {
        clearInterval(cameraPreviewInterval);
        cameraPreviewInterval = null;
    }

    const previewImg = document.getElementById('camera-preview-img');
    const placeholder = document.getElementById('camera-placeholder');

    previewImg.style.display = 'none';
    placeholder.style.display = 'block';

    showToast('Preview stopped', 'success');
}

async function captureCameraPhoto() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    showToast('Capturing photo...', 'success');

    try {
        const response = await fetch('/api/camera/capture', { method: 'POST' });

        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);

            // Download the photo
            const a = document.createElement('a');
            a.href = url;
            a.download = `camera_${Date.now()}.png`;
            a.click();

            showToast('Photo captured and downloaded!', 'success');
        } else {
            showToast('Failed to capture photo', 'error');
        }
    } catch (error) {
        showToast('Error capturing photo: ' + error.message, 'error');
    }
}

// Gallery Functions
async function refreshGallery() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/gallery/photos');
        const photos = await response.json();

        const gridEl = document.getElementById('gallery-grid');

        if (photos.length === 0) {
            gridEl.innerHTML = '<div class="empty-state"><p>No photos found in gallery</p></div>';
            return;
        }

        gridEl.innerHTML = photos.map(photo => `
            <div class="gallery-item" onclick="downloadPhoto('${photo.path}')">
                <div class="gallery-thumb" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; color: white; font-size: 48px;">
                    📷
                </div>
                <div class="gallery-info">
                    <div class="gallery-name">${escapeHtml(photo.name)}</div>
                    <div class="gallery-meta">${photo.date} • ${formatBytes(photo.size)}</div>
                </div>
                <div class="gallery-download">📥 Download</div>
            </div>
        `).join('');

        showToast(`Loaded ${photos.length} photos`, 'success');
    } catch (error) {
        console.error('Failed to load gallery:', error);
        showToast('Failed to load gallery', 'error');
    }
}

async function downloadPhoto(path) {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    showToast('Downloading photo...', 'success');

    try {
        const response = await fetch(`/api/gallery/download?path=${encodeURIComponent(path)}`);

        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);

            const a = document.createElement('a');
            a.href = url;
            a.download = path.split('/').pop();
            a.click();

            showToast('Photo downloaded!', 'success');
        } else {
            showToast('Failed to download photo', 'error');
        }
    } catch (error) {
        showToast('Error downloading photo: ' + error.message, 'error');
    }
}

function formatBytes(bytes) {
    if (!bytes || bytes == '0') return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}
