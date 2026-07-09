// System Alerts Ticker and Toast Notifications Manager

class AlertsManager {
    constructor() {
        this.container = document.getElementById('toastContainer');
        this.alertIcons = {
            rain: 'fa-cloud-showers-heavy',
            flood: 'fa-house-tsunami',
            cyclone: 'fa-tornado',
            fire: 'fa-fire',
            earthquake: 'fa-house-crack'
        };
        
        this.alertColors = {
            rain: '#0984e3',
            flood: '#2980b9',
            cyclone: '#1abc9c',
            fire: '#e74c3c',
            earthquake: '#e67e22'
        };

        this.preloadedAlerts = [
            { id: 'earthquake', title: 'Earthquake Warning', desc: 'Minor tremors detected near the tectonic fault lines. Practice "Drop, Cover, and Hold on".', type: 'earthquake' },
            { id: 'flood', title: 'Flash Flood Watch', desc: 'Heavy rains are causing rapid river level elevation. Move away from low-lying areas.', type: 'flood' },
            { id: 'fire', title: 'Wildfire Warning', desc: 'Dry wind warnings issued. Exercise caution with open campfires.', type: 'fire' },
            { id: 'cyclone', title: 'Cyclone Alert', desc: 'Category 2 Storm forming in Ocean Gulf. Prep safety survival kits.', type: 'cyclone' }
        ];

        this.init();
    }

    init() {
        // Schedule random simulation alerts every 30-40 seconds to simulate a live warnings desk
        setInterval(() => {
            const randomAlert = this.preloadedAlerts[Math.floor(Math.random() * this.preloadedAlerts.length)];
            this.showToast(randomAlert.title, randomAlert.desc, randomAlert.type);
        }, 35000);

        // Bind bell icon to fire off a summary of all active alerts
        const trigger = document.getElementById('triggerAlertPanel');
        if (trigger) {
            trigger.addEventListener('click', () => {
                this.playWarningSound(800, 0.15);
                this.showToast("Academy Security Status", "All communications online. 4 weather warnings active globally.", "rain");
            });
        }
    }

    // Play warning alert synthetically using Web Audio API
    playWarningSound(frequency = 600, duration = 0.2) {
        try {
            const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const oscillator = audioCtx.createOscillator();
            const gainNode = audioCtx.createGain();

            oscillator.type = 'triangle';
            oscillator.frequency.setValueAtTime(frequency, audioCtx.currentTime);
            
            // Sweep frequency for emergency siren effect
            oscillator.frequency.exponentialRampToValueAtTime(frequency + 300, audioCtx.currentTime + duration);

            gainNode.gain.setValueAtTime(0.08, audioCtx.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);

            oscillator.connect(gainNode);
            gainNode.connect(audioCtx.destination);

            oscillator.start();
            oscillator.stop(audioCtx.currentTime + duration);
        } catch (e) {
            console.warn("Audio Context blocked by browser autoplay settings.", e);
        }
    }

    showToast(title, desc, type) {
        if (!this.container) return;

        const toast = document.createElement('div');
        toast.className = 'toast-alert';
        
        const iconName = this.alertIcons[type] || 'fa-triangle-exclamation';
        const color = this.alertColors[type] || '#2563eb';

        toast.innerHTML = `
            <div class="toast-icon" style="color: ${color}">
                <i class="fa-solid ${iconName}"></i>
            </div>
            <div class="toast-content">
                <div class="toast-title">${title}</div>
                <div class="toast-desc">${desc}</div>
            </div>
            <div class="toast-close">
                <i class="fa-solid fa-xmark"></i>
            </div>
        `;

        this.container.appendChild(toast);
        this.playWarningSound(700, 0.25);

        // Click close handler
        const closeBtn = toast.querySelector('.toast-close');
        closeBtn.addEventListener('click', () => {
            toast.style.transform = 'translateX(100px)';
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 300);
        });

        // Auto remove toast
        setTimeout(() => {
            if (toast.parentNode) {
                toast.style.transform = 'translateX(100px)';
                toast.style.opacity = '0';
                setTimeout(() => toast.remove(), 300);
            }
        }, 8000);
    }
}

// Initialise window global alert dispatcher
window.addEventListener('DOMContentLoaded', () => {
    window.alertsManager = new AlertsManager();
});
