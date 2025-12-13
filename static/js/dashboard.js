// ChronoFinance Dashboard - Revolutionary Cryptography UI

// Initialize Socket.IO
const socket = io();

// State
let institutions = [];
let messages = [];
let operations = [];

// Charts
let operationsChart = null;
let methodsChart = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    initCharts();
    loadInitialData();
    setupSocketListeners();
    updateBlockchainStatus();
    
    // Periodic updates
    setInterval(updateBlockchainStatus, 30000);
});

// Particles.js Configuration
function initParticles() {
    particlesJS('particles-js', {
        particles: {
            number: { value: 80, density: { enable: true, value_area: 800 } },
            color: { value: '#3b82f6' },
            shape: { type: 'circle' },
            opacity: { value: 0.3, random: true },
            size: { value: 3, random: true },
            line_linked: {
                enable: true,
                distance: 150,
                color: '#3b82f6',
                opacity: 0.2,
                width: 1
            },
            move: {
                enable: true,
                speed: 2,
                direction: 'none',
                random: false,
                straight: false,
                out_mode: 'out',
                bounce: false
            }
        },
        interactivity: {
            detect_on: 'canvas',
            events: {
                onhover: { enable: true, mode: 'grab' },
                onclick: { enable: true, mode: 'push' },
                resize: true
            },
            modes: {
                grab: { distance: 140, line_linked: { opacity: 0.5 } },
                push: { particles_nb: 4 }
            }
        },
        retina_detect: true
    });
}

// Initialize Charts
function initCharts() {
    // Operations Timeline Chart
    const opCtx = document.getElementById('operations-chart').getContext('2d');
    operationsChart = new Chart(opCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Encryptions',
                    data: [],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Decryptions',
                    data: [],
                    borderColor: '#8b5cf6',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    fill: true,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: '#9ca3af' }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#6b7280' }
                },
                y: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#6b7280' }
                }
            }
        }
    });

    // Encryption Methods Chart
    const methodCtx = document.getElementById('methods-chart').getContext('2d');
    methodsChart = new Chart(methodCtx, {
        type: 'doughnut',
        data: {
            labels: ['AES-256-GCM', 'RSA-OAEP', 'ECDSA-P384', 'X25519'],
            datasets: [{
                data: [40, 25, 20, 15],
                backgroundColor: [
                    '#3b82f6',
                    '#8b5cf6',
                    '#10b981',
                    '#f59e0b'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#9ca3af', padding: 20 }
                }
            }
        }
    });
}

// Load Initial Data
async function loadInitialData() {
    try {
        // Load status
        const statusRes = await fetch('/api/status');
        const status = await statusRes.json();
        updateStats(status.stats);
        document.getElementById('security-level').textContent = status.security_level;

        // Load institutions
        const instRes = await fetch('/api/institutions');
        const instData = await instRes.json();
        institutions = instData.institutions;
        renderInstitutions();

        // Load messages
        const msgRes = await fetch('/api/messages');
        const msgData = await msgRes.json();
        messages = msgData.messages;
        renderMessages();

        // Load operations
        const opsRes = await fetch('/api/operations');
        const opsData = await opsRes.json();
        operations = opsData.operations;
        renderOperations();

    } catch (error) {
        console.error('Error loading initial data:', error);
        showToast('Failed to load data', 'error');
    }
}

// Socket Listeners
function setupSocketListeners() {
    socket.on('connected', (data) => {
        console.log('WebSocket connected:', data);
    });

    socket.on('stats_update', (stats) => {
        updateStats(stats);
    });

    socket.on('operation_update', (operation) => {
        operations.unshift(operation);
        if (operations.length > 100) operations = operations.slice(0, 100);
        renderOperations();
        
        // Show toast for new operation
        const icon = operation.status === 'success' ? 'check-circle' : 'times-circle';
        showToast(`${operation.type}: ${operation.status}`, operation.status === 'success' ? 'success' : 'error');
    });
}

// Update Stats Display
function updateStats(stats) {
    animateNumber('stat-encryptions', stats.total_encryptions);
    animateNumber('stat-decryptions', stats.total_decryptions);
    animateNumber('stat-signatures', stats.total_signatures);
    animateNumber('stat-keys', stats.active_keys);
    animateNumber('stat-anchors', stats.blockchain_anchors);
    animateNumber('stat-verifications', stats.total_verifications);
}

// Animate Number Change
function animateNumber(elementId, newValue) {
    const element = document.getElementById(elementId);
    const currentValue = parseInt(element.textContent) || 0;
    
    if (currentValue === newValue) return;
    
    const duration = 500;
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const easeOutQuad = 1 - (1 - progress) * (1 - progress);
        const value = Math.floor(currentValue + (newValue - currentValue) * easeOutQuad);
        
        element.textContent = value.toLocaleString();
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

// Render Institutions
function renderInstitutions() {
    const container = document.getElementById('institutions-list');
    
    if (institutions.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-building-columns"></i>
                <p>No institutions yet. Add one to get started!</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = institutions.map(inst => `
        <div class="institution-card" data-id="${inst.key_id}">
            <div class="name">
                <i class="fas fa-building-columns"></i>
                ${inst.name}
            </div>
            <div class="details">
                <span class="detail-item">
                    <i class="fas fa-key"></i>
                    ${inst.key_id.substring(0, 12)}...
                </span>
                <span class="detail-item">
                    <i class="fas fa-shield-alt"></i>
                    ${inst.algorithm}
                </span>
                <span class="detail-item">
                    <i class="fas fa-lock"></i>
                    ${inst.security_level}
                </span>
            </div>
        </div>
    `).join('');
    
    // Update dropdowns
    updateInstitutionDropdowns();
}

// Render Messages
function renderMessages() {
    const container = document.getElementById('messages-list');
    document.getElementById('message-count').textContent = `${messages.length} messages`;
    
    if (messages.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-envelope-open-text"></i>
                <p>No secure messages yet.</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = messages.map(msg => `
        <div class="message-item" onclick="selectMessage('${msg.id}')">
            <div class="message-header">
                <span class="message-id">${msg.id}</span>
                <span class="message-time">${formatTime(msg.created_at)}</span>
            </div>
            <div class="message-route">
                <span>${msg.sender}</span>
                <i class="fas fa-arrow-right"></i>
                <span>${msg.recipient}</span>
            </div>
            <div class="message-badges">
                ${msg.zkp_enabled ? '<span class="badge badge-zkp">ZKP</span>' : ''}
                ${msg.threshold_enabled ? '<span class="badge badge-threshold">Threshold</span>' : ''}
            </div>
        </div>
    `).join('');
    
    // Update decrypt dropdown
    updateDecryptDropdown();
}

// Render Operations
function renderOperations() {
    const container = document.getElementById('operations-feed');
    
    if (operations.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-bolt"></i>
                <p>No operations recorded yet.</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = operations.slice(0, 20).map(op => `
        <div class="operation-item ${op.status}">
            <div class="operation-icon">
                <i class="fas ${getOperationIcon(op.type)}"></i>
            </div>
            <div class="operation-content">
                <div class="operation-type">${formatOperationType(op.type)}</div>
                <div class="operation-details">${formatOperationDetails(op.details)}</div>
                <div class="operation-time">${formatTime(op.timestamp)}</div>
            </div>
        </div>
    `).join('');
}

// Get Operation Icon
function getOperationIcon(type) {
    const icons = {
        'KEY_GENERATION': 'fa-key',
        'ENCRYPTION': 'fa-lock',
        'DECRYPTION': 'fa-unlock',
        'SYMMETRIC_KEY_GEN': 'fa-key',
        'SIGNATURE': 'fa-signature',
        'VERIFICATION': 'fa-check-double'
    };
    return icons[type] || 'fa-cog';
}

// Format Operation Type
function formatOperationType(type) {
    return type.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

// Format Operation Details
function formatOperationDetails(details) {
    if (typeof details === 'object') {
        return Object.entries(details)
            .map(([key, value]) => `${key}: ${value}`)
            .join(' | ');
    }
    return details;
}

// Format Time
function formatTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        second: '2-digit'
    });
}

// Update Institution Dropdowns
function updateInstitutionDropdowns() {
    const senderSelect = document.getElementById('sender-institution');
    const recipientSelect = document.getElementById('recipient-institution');
    
    if (!senderSelect || !recipientSelect) return;
    
    const options = institutions.map(inst => 
        `<option value="${inst.key_id}">${inst.name}</option>`
    ).join('');
    
    senderSelect.innerHTML = options || '<option value="">No institutions available</option>';
    recipientSelect.innerHTML = options || '<option value="">No institutions available</option>';
}

// Update Decrypt Dropdown
function updateDecryptDropdown() {
    const select = document.getElementById('decrypt-message-id');
    if (!select) return;
    
    const options = messages.map(msg => 
        `<option value="${msg.id}">${msg.id} (${msg.sender} → ${msg.recipient})</option>`
    ).join('');
    
    select.innerHTML = options || '<option value="">No messages available</option>';
}

// Modal Functions
function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
    
    if (modalId === 'encrypt-modal') {
        updateInstitutionDropdowns();
    } else if (modalId === 'decrypt-modal') {
        updateDecryptDropdown();
        document.getElementById('decrypt-result').style.display = 'none';
    }
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// Close modal on outside click
document.querySelectorAll('.modal').forEach(modal => {
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('active');
        }
    });
});

// Create Institution
async function createInstitution() {
    const name = document.getElementById('institution-name').value;
    const keyType = document.getElementById('key-algorithm').value;
    
    if (!name) {
        showToast('Please enter an institution name', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/institutions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, key_type: keyType })
        });
        
        const data = await response.json();
        
        if (data.success) {
            institutions.push(data.institution);
            renderInstitutions();
            closeModal('institution-modal');
            document.getElementById('institution-name').value = '';
            showToast(`Institution "${name}" created successfully!`, 'success');
        } else {
            showToast(data.error || 'Failed to create institution', 'error');
        }
    } catch (error) {
        showToast('Network error', 'error');
    }
}

// Encrypt Message
async function encryptMessage() {
    const senderId = document.getElementById('sender-institution').value;
    const recipientId = document.getElementById('recipient-institution').value;
    const transactionType = document.getElementById('transaction-type').value;
    const amount = parseFloat(document.getElementById('transaction-amount').value);
    const currency = document.getElementById('transaction-currency').value;
    const reference = document.getElementById('transaction-reference').value;
    const enableZkp = document.getElementById('enable-zkp').checked;
    const enableThreshold = document.getElementById('enable-threshold').checked;
    
    if (!senderId || !recipientId) {
        showToast('Please select sender and recipient', 'error');
        return;
    }
    
    if (senderId === recipientId) {
        showToast('Sender and recipient must be different', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/encrypt', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                sender_id: senderId,
                recipient_id: recipientId,
                message: {
                    transaction_type: transactionType,
                    amount: amount,
                    currency: currency,
                    reference: reference
                },
                enable_zkp: enableZkp,
                enable_threshold: enableThreshold
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Reload messages
            const msgRes = await fetch('/api/messages');
            const msgData = await msgRes.json();
            messages = msgData.messages;
            renderMessages();
            
            closeModal('encrypt-modal');
            showToast('Message encrypted successfully!', 'success');
            
            // Reload status
            const statusRes = await fetch('/api/status');
            const status = await statusRes.json();
            updateStats(status.stats);
        } else {
            showToast(data.error || 'Encryption failed', 'error');
        }
    } catch (error) {
        showToast('Network error', 'error');
    }
}

// Decrypt Message
async function decryptMessage() {
    const messageId = document.getElementById('decrypt-message-id').value;
    
    if (!messageId) {
        showToast('Please select a message', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/decrypt', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message_id: messageId })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Show result
            const resultDiv = document.getElementById('decrypt-result');
            const contentDiv = document.getElementById('decrypt-content');
            
            contentDiv.innerHTML = `
                <div style="margin-bottom: 10px;">
                    <strong>Verification:</strong><br>
                    Signature: ${data.verification.signature_verified ? '✅ Valid' : '❌ Invalid'}<br>
                    ZKP: ${data.verification.zkp_verified ? '✅ Verified' : '⏺️ N/A'}<br>
                    Blockchain: ${data.verification.blockchain_verified ? '✅ Anchored' : '⏺️ N/A'}
                </div>
                <div style="margin-bottom: 10px;">
                    <strong>Data:</strong><br>
                    ${JSON.stringify(data.data, null, 2)}
                </div>
                <div>
                    <strong>Security Level:</strong> ${data.security_level}
                </div>
            `;
            
            resultDiv.style.display = 'block';
            showToast('Message decrypted successfully!', 'success');
            
            // Reload status
            const statusRes = await fetch('/api/status');
            const status = await statusRes.json();
            updateStats(status.stats);
        } else {
            showToast(data.error || 'Decryption failed', 'error');
        }
    } catch (error) {
        showToast('Network error', 'error');
    }
}

// Select Message for Decryption
function selectMessage(messageId) {
    openModal('decrypt-modal');
    document.getElementById('decrypt-message-id').value = messageId;
}

// Update Blockchain Status
async function updateBlockchainStatus() {
    try {
        const response = await fetch('/api/blockchain-status');
        const data = await response.json();
        
        const blockHeightEl = document.getElementById('block-height');
        const blockchainBadge = document.getElementById('blockchain-badge');
        
        if (data.available) {
            blockHeightEl.textContent = data.block_height.toLocaleString();
            blockchainBadge.textContent = 'Connected';
            blockchainBadge.classList.add('active');
        } else {
            blockHeightEl.textContent = 'Offline';
            blockchainBadge.textContent = 'Offline';
            blockchainBadge.classList.remove('active');
        }
    } catch (error) {
        document.getElementById('block-height').textContent = 'Error';
    }
}

// Toast Notification
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-times-circle',
        info: 'fa-info-circle'
    };
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <i class="fas ${icons[type]} toast-icon"></i>
        <span class="toast-message">${message}</span>
    `;
    
    container.appendChild(toast);
    
    // Remove after 4 seconds
    setTimeout(() => {
        toast.style.animation = 'toastSlideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal.active').forEach(modal => {
            modal.classList.remove('active');
        });
    }
});
