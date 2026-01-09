/**
 * Cricket Injury Prevention System - Enhanced Frontend JavaScript
 * Features: Toast notifications, theme toggle, improved UX
 */

// ==================== State Management ====================
const state = {
    currentMode: 'upload',
    selectedFile: null,
    isLiveRunning: false,
    theme: localStorage.getItem('theme') || 'dark'
};

// ==================== DOM Elements ====================
const elements = {
    // Mode elements
    uploadMode: document.getElementById('upload-mode'),
    liveMode: document.getElementById('live-mode'),

    // Upload elements
    imageInput: document.getElementById('imageInput'),
    dropZone: document.getElementById('dropZone'),
    uploadPlaceholder: document.getElementById('uploadPlaceholder'),
    previewContainer: document.getElementById('previewContainer'),
    previewImage: document.getElementById('previewImage'),
    analyzeBtn: document.getElementById('analyzeBtn'),
    uploadResults: document.getElementById('uploadResults'),

    // Live elements
    liveVideo: document.getElementById('liveVideo'),
    videoPlaceholder: document.getElementById('videoPlaceholder'),
    videoOverlay: document.getElementById('videoOverlay'),
    startCameraBtn: document.getElementById('startCameraBtn'),
    stopCameraBtn: document.getElementById('stopCameraBtn'),

    // Theme & toast
    themeToggle: document.getElementById('themeToggle'),
    toastContainer: document.getElementById('toastContainer')
};

// ==================== Toast Notifications ====================
function showToast(message, type = 'success', duration = 4000) {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    const icons = {
        success: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22,4 12,14.01 9,11.01"/></svg>',
        error: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>',
        warning: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'
    };

    toast.innerHTML = `
        <span class="toast-icon">${icons[type] || icons.success}</span>
        <span class="toast-message">${escapeHtml(message)}</span>
    `;

    elements.toastContainer.appendChild(toast);

    // Auto remove
    setTimeout(() => {
        toast.classList.add('toast-exit');
        setTimeout(() => toast.remove(), 300);
    }, duration);

    return toast;
}

// ==================== Theme Toggle ====================
function initTheme() {
    document.documentElement.setAttribute('data-theme', state.theme);
}

function toggleTheme() {
    state.theme = state.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', state.theme);
    localStorage.setItem('theme', state.theme);
    showToast(`Switched to ${state.theme} mode`, 'success', 2000);
}

// ==================== Mode Switching ====================
function switchMode(mode) {
    state.currentMode = mode;

    // Update tab buttons
    document.querySelectorAll('.mode-tab').forEach(btn => {
        const isActive = btn.dataset.mode === mode;
        btn.classList.toggle('active', isActive);
        btn.setAttribute('aria-selected', isActive);
    });

    // Show/hide content panels
    elements.uploadMode.classList.toggle('active', mode === 'upload');
    elements.liveMode.classList.toggle('active', mode === 'live');

    // Stop camera if switching away from live mode
    if (mode !== 'live' && state.isLiveRunning) {
        stopCamera();
    }
}

// ==================== File Upload Handling ====================
function initDropZone() {
    const dropZone = elements.dropZone;

    // Click to upload
    dropZone.addEventListener('click', () => elements.imageInput.click());

    // Keyboard accessibility
    dropZone.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            elements.imageInput.click();
        }
    });

    // Drag events
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // File input change
    elements.imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

function handleFileSelect(file) {
    // Validate file type
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/webp'];
    if (!validTypes.includes(file.type)) {
        showToast('Invalid file type. Please upload PNG, JPG, JPEG, GIF, or WEBP.', 'error');
        return;
    }

    // Validate file size (max 16MB)
    if (file.size > 16 * 1024 * 1024) {
        showToast('File too large. Maximum size is 16MB.', 'error');
        return;
    }

    state.selectedFile = file;

    // Show preview with animation
    const reader = new FileReader();
    reader.onload = (e) => {
        elements.previewImage.src = e.target.result;
        elements.uploadPlaceholder.style.display = 'none';
        elements.previewContainer.style.display = 'block';

        // Add entrance animation
        elements.previewContainer.style.animation = 'fadeSlideIn 0.3s ease';
    };
    reader.readAsDataURL(file);

    // Enable analyze button
    elements.analyzeBtn.disabled = false;

    // Hide previous results
    elements.uploadResults.style.display = 'none';

    showToast('Image loaded successfully!', 'success', 2000);
}

function removeImage(event) {
    event.stopPropagation();

    state.selectedFile = null;
    elements.imageInput.value = '';

    elements.previewContainer.style.display = 'none';
    elements.uploadPlaceholder.style.display = 'block';

    elements.analyzeBtn.disabled = true;
    elements.uploadResults.style.display = 'none';

    showToast('Image removed', 'warning', 2000);
}

// ==================== Image Analysis ====================
async function analyzeImage() {
    if (!state.selectedFile) return;

    const btnContent = elements.analyzeBtn.querySelector('.btn-content');
    const btnLoader = elements.analyzeBtn.querySelector('.btn-loader');

    // Show loading state
    btnContent.style.display = 'none';
    btnLoader.style.display = 'flex';
    elements.analyzeBtn.disabled = true;

    try {
        const formData = new FormData();
        formData.append('image', state.selectedFile);

        const response = await fetch('/analyze_image', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.error) {
            showToast(data.error, 'error');
            return;
        }

        displayResults(data);
        showToast('Analysis complete!', 'success');

    } catch (error) {
        showToast('Failed to analyze image. Please try again.', 'error');
        console.error('Analysis error:', error);
    } finally {
        btnContent.style.display = 'flex';
        btnLoader.style.display = 'none';
        elements.analyzeBtn.disabled = false;
    }
}

function displayResults(data) {
    const results = elements.uploadResults;
    results.style.display = 'block';

    // Smooth scroll to results
    setTimeout(() => {
        results.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);

    // Display annotated image
    document.getElementById('annotatedImage').src = data.annotated_image;

    // Display risk level with animation
    const riskLevelEl = document.getElementById('riskLevel');
    const riskLevel = data.analysis.risk_level.toLowerCase();
    riskLevelEl.textContent = data.analysis.risk_level;
    riskLevelEl.className = 'risk-badge ' + riskLevel;

    // Update risk meter
    const riskMeter = document.getElementById('riskMeter');
    riskMeter.className = 'meter-fill ' + riskLevel;

    // Display risk details with staggered animation
    const riskDetailsEl = document.getElementById('riskDetails');
    riskDetailsEl.innerHTML = data.analysis.risk_details
        .map((detail, index) => `
            <li style="animation: fadeSlideIn 0.3s ease ${index * 0.1}s both">
                ${escapeHtml(detail)}
            </li>
        `).join('');

    // Display angles
    const anglesGridEl = document.getElementById('anglesGrid');
    const angleLabels = {
        'neck': 'Neck',
        'right_elbow': 'R. Elbow',
        'left_elbow': 'L. Elbow',
        'right_wrist': 'R. Wrist',
        'left_wrist': 'L. Wrist',
        'right_hip': 'R. Hip',
        'left_hip': 'L. Hip',
        'right_knee': 'R. Knee',
        'left_knee': 'L. Knee',
        'right_ankle': 'R. Ankle',
        'left_ankle': 'L. Ankle'
    };

    anglesGridEl.innerHTML = Object.entries(data.analysis.angles)
        .map(([key, value], index) => `
            <div class="angle-item" style="animation: fadeSlideIn 0.3s ease ${index * 0.05}s both">
                <span class="label">${angleLabels[key] || key}</span>
                <span class="value">${value}°</span>
            </div>
        `).join('');

    // Display cricket alerts
    const alertsEl = document.getElementById('cricketAlerts');
    if (data.analysis.cricket_alerts && data.analysis.cricket_alerts.length > 0) {
        alertsEl.innerHTML = data.analysis.cricket_alerts
            .map((alert, index) => `
                <li style="animation: fadeSlideIn 0.3s ease ${index * 0.1}s both">
                    ${escapeHtml(alert)}
                </li>
            `).join('');
    } else {
        alertsEl.innerHTML = `
            <li class="no-alerts" style="animation: fadeSlideIn 0.3s ease">
                No cricket-specific concerns detected. Great form!
            </li>
        `;
    }
}

// ==================== Live Camera Functions ====================
function startCamera() {
    state.isLiveRunning = true;

    // Update UI
    elements.liveVideo.src = '/video_feed';
    elements.liveVideo.style.display = 'block';
    elements.videoPlaceholder.style.display = 'none';
    elements.videoOverlay.style.display = 'block';

    elements.startCameraBtn.disabled = true;
    elements.stopCameraBtn.disabled = false;

    showToast('Camera started. Detecting pose...', 'success');
}

async function stopCamera() {
    state.isLiveRunning = false;

    // Stop the video feed
    elements.liveVideo.src = '';
    elements.liveVideo.style.display = 'none';
    elements.videoPlaceholder.style.display = 'flex';
    elements.videoOverlay.style.display = 'none';

    elements.startCameraBtn.disabled = false;
    elements.stopCameraBtn.disabled = true;

    // Notify backend to release camera
    try {
        await fetch('/stop_camera', { method: 'POST' });
        showToast('Camera stopped', 'warning', 2000);
    } catch (error) {
        console.error('Error stopping camera:', error);
    }
}

// ==================== Utility Functions ====================
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function removeError() {
    const existing = document.getElementById('errorMessage');
    if (existing) {
        existing.remove();
    }
}

// ==================== Initialization ====================
function init() {
    // Initialize theme
    initTheme();

    // Set up event listeners
    elements.themeToggle?.addEventListener('click', toggleTheme);

    // Initialize drop zone
    initDropZone();

    // Set initial mode
    switchMode('upload');

    // Handle page unload - stop camera
    window.addEventListener('beforeunload', () => {
        if (state.isLiveRunning) {
            stopCamera();
        }
    });

    // Handle visibility change - pause camera when tab is hidden
    document.addEventListener('visibilitychange', () => {
        if (document.hidden && state.isLiveRunning) {
            // Optionally pause camera when tab is not visible
            // stopCamera();
        }
    });

    console.log('Cricket Injury Prevention System initialized');
}

// Start the app when DOM is ready
document.addEventListener('DOMContentLoaded', init);

// Expose functions globally for onclick handlers
window.switchMode = switchMode;
window.analyzeImage = analyzeImage;
window.removeImage = removeImage;
window.startCamera = startCamera;
window.stopCamera = stopCamera;
