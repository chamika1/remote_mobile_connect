// Refresh call history
async function refreshCallHistory() {
    if (!connected) {
        showToast('Not connected to phone', 'error');
        return;
    }

    try {
        const response = await fetch('/api/calls/history');
        const calls = await response.json();

        const listEl = document.getElementById('call-history-list');

        if (calls.length === 0) {
            listEl.innerHTML = '<div class="empty-state"><p>No recent calls</p></div>';
            return;
        }

        listEl.innerHTML = calls.map(call => {
            const typeClass = call.type.toLowerCase();
            return `
                <div class="call-item ${typeClass}">
                    <div>
                        <div class="call-number">${escapeHtml(call.number || 'Unknown')}</div>
                        <div class="call-meta">
                            ${call.date} • ${call.duration}
                        </div>
                    </div>
                    <div class="call-type ${typeClass}">
                        ${call.type}
                    </div>
                </div>
            `;
        }).join('');

        showToast(`Loaded ${calls.length} calls`, 'success');
    } catch (error) {
        console.error('Failed to load call history:', error);
        showToast('Failed to load call history', 'error');
    }
}
