// Interactive Disaster Simulation Engine

class SimulationGame {
    constructor(scenarios) {
        this.scenarios = scenarios;
        this.currentStep = 0;
        this.score = 100;
        this.xpAwarded = 0;
        this.timer = 15;
        this.timerInterval = null;
        
        // Sound state
        this.audioCtx = null;
        this.sirenNode = null;
        this.isMuted = false;
        
        // DOM bindings
        this.sceneTitle = document.getElementById('simSceneTitle');
        this.sceneText = document.getElementById('simSceneText');
        this.optionsContainer = document.getElementById('simOptionsContainer');
        this.timerDisplay = document.getElementById('simTimer');
        this.scoreDisplay = document.getElementById('simScoreBoard');
        this.progressFill = document.getElementById('simProgressFill');
        this.progressText = document.getElementById('simProgressText');
        this.finishedOverlay = document.getElementById('finishedOverlay');
        this.finalXPBoard = document.getElementById('finalXPBoard');
        this.sirenMuteBtn = document.getElementById('sirenMuteBtn');

        this.init();
    }

    init() {
        this.loadScenario();
        this.startSiren();
        
        if (this.sirenMuteBtn) {
            this.sirenMuteBtn.addEventListener('click', () => {
                this.toggleSiren();
            });
        }
    }

    // Web Audio Synthesizer: Continuous emergency alert sweep
    startSiren() {
        try {
            this.audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const gainNode = this.audioCtx.createGain();
            gainNode.gain.setValueAtTime(0.04, this.audioCtx.currentTime); // Low background volume
            
            const osc = this.audioCtx.createOscillator();
            osc.type = 'sawtooth';
            osc.frequency.setValueAtTime(400, this.audioCtx.currentTime);

            // Sweep oscillator up and down continuously
            let time = this.audioCtx.currentTime;
            for (let i = 0; i < 60; i++) {
                osc.frequency.linearRampToValueAtTime(700, time + 0.6);
                osc.frequency.linearRampToValueAtTime(400, time + 1.2);
                time += 1.2;
            }

            osc.connect(gainNode);
            gainNode.connect(this.audioCtx.destination);
            osc.start();
            
            this.sirenNode = osc;
        } catch (e) {
            console.warn("AudioContext blocked or siren synthesis failed.");
        }
    }

    stopSiren() {
        if (this.sirenNode) {
            try {
                this.sirenNode.stop();
            } catch(e) {}
            this.sirenNode = null;
        }
    }

    toggleSiren() {
        if (this.isMuted) {
            this.startSiren();
            this.sirenMuteBtn.innerHTML = '<i class="fa-solid fa-volume-xmark"></i> Mute Alarm';
            this.isMuted = false;
        } else {
            this.stopSiren();
            this.sirenMuteBtn.innerHTML = '<i class="fa-solid fa-volume-high"></i> Play Alarm';
            this.isMuted = true;
        }
    }

    playChoiceBeep(isCorrect) {
        if (this.isMuted || !this.audioCtx) return;
        try {
            const tempOsc = this.audioCtx.createOscillator();
            const tempGain = this.audioCtx.createGain();
            
            tempOsc.type = 'sine';
            tempOsc.frequency.setValueAtTime(isCorrect ? 880 : 220, this.audioCtx.currentTime);
            
            // Double tone if correct
            if (isCorrect) {
                tempOsc.frequency.setValueAtTime(1100, this.audioCtx.currentTime + 0.1);
            }
            
            tempGain.gain.setValueAtTime(0.1, this.audioCtx.currentTime);
            tempGain.gain.exponentialRampToValueAtTime(0.01, this.audioCtx.currentTime + 0.3);
            
            tempOsc.connect(tempGain);
            tempGain.connect(this.audioCtx.destination);
            
            tempOsc.start();
            tempOsc.stop(this.audioCtx.currentTime + 0.35);
        } catch(e) {}
    }

    loadScenario() {
        if (this.currentStep >= this.scenarios.length) {
            this.endGame();
            return;
        }

        const scenario = this.scenarios[this.currentStep];
        this.sceneTitle.textContent = scenario.title;
        this.sceneText.textContent = scenario.description;
        
        // Update Progress UI
        const progressPercentage = ((this.currentStep) / this.scenarios.length) * 100;
        this.progressFill.style.width = `${progressPercentage}%`;
        this.progressText.textContent = `Scenario ${this.currentStep + 1} of ${this.scenarios.length}`;

        // Clear choices
        this.optionsContainer.innerHTML = '';

        // Render options buttons
        scenario.options.forEach((opt, index) => {
            const btn = document.createElement('button');
            btn.className = 'sim-option-btn';
            btn.innerHTML = `<span class="option-idx">${String.fromCharCode(65 + index)}</span> <span>${opt.text}</span>`;
            
            btn.addEventListener('click', () => {
                this.handleOptionSelection(btn, opt.is_correct, scenario.explanation);
            });
            this.optionsContainer.appendChild(btn);
        });

        // Reset and trigger timer
        this.timer = 15;
        this.timerDisplay.textContent = `${this.timer}s`;
        this.timerDisplay.style.color = 'var(--danger)';
        
        clearInterval(this.timerInterval);
        this.timerInterval = setInterval(() => {
            this.timer--;
            this.timerDisplay.textContent = `${this.timer}s`;
            
            if (this.timer <= 0) {
                clearInterval(this.timerInterval);
                this.handleTimeout();
            }
        }, 1000);
    }

    handleOptionSelection(selectedBtn, isCorrect, explanation) {
        clearInterval(this.timerInterval);
        
        // Disable all buttons in container
        const buttons = this.optionsContainer.querySelectorAll('.sim-option-btn');
        buttons.forEach(btn => btn.style.pointerEvents = 'none');

        // Play feedback sounds
        this.playChoiceBeep(isCorrect);

        if (isCorrect) {
            selectedBtn.classList.add('correct');
            selectedBtn.innerHTML += ` <i class="fa-solid fa-circle-check" style="margin-left: auto;"></i>`;
            this.score = Math.min(100, this.score + 10);
        } else {
            selectedBtn.classList.add('wrong');
            selectedBtn.innerHTML += ` <i class="fa-solid fa-circle-xmark" style="margin-left: auto;"></i>`;
            this.score = Math.max(10, this.score - 30);
            
            // Highlight the correct option
            const scenario = this.scenarios[this.currentStep];
            const correctIndex = scenario.options.findIndex(o => o.is_correct);
            if (correctIndex !== -1 && buttons[correctIndex]) {
                buttons[correctIndex].classList.add('correct');
            }
        }
        
        this.scoreDisplay.textContent = this.score;

        // Display choice explanation brief banner
        const expBox = document.createElement('p');
        expBox.style.marginTop = '20px';
        expBox.style.fontStyle = 'italic';
        expBox.style.fontSize = '14px';
        expBox.style.color = 'var(--text-secondary)';
        expBox.innerHTML = `<b>Feedback:</b> ${explanation}`;
        this.optionsContainer.appendChild(expBox);

        // Pause to show feedback and advance
        setTimeout(() => {
            this.currentStep++;
            this.loadScenario();
        }, 3500);
    }

    handleTimeout() {
        this.score = Math.max(10, this.score - 30);
        this.scoreDisplay.textContent = this.score;

        // Show toast
        if (window.alertsManager) {
            window.alertsManager.showToast("Time Out!", "Decisions must be quick in disasters. Score deducted.", "fire");
        }

        // Highlight correct option
        const buttons = this.optionsContainer.querySelectorAll('.sim-option-btn');
        buttons.forEach(btn => btn.style.pointerEvents = 'none');
        const scenario = this.scenarios[this.currentStep];
        const correctIndex = scenario.options.findIndex(o => o.is_correct);
        if (correctIndex !== -1 && buttons[correctIndex]) {
            buttons[correctIndex].classList.add('correct');
        }

        setTimeout(() => {
            this.currentStep++;
            this.loadScenario();
        }, 3000);
    }

    endGame() {
        clearInterval(this.timerInterval);
        this.stopSiren();
        
        // Stop background pulse on siren header panel
        const sirenPanel = document.getElementById('sirenPanel');
        if (sirenPanel) {
            sirenPanel.classList.remove('siren-active');
            sirenPanel.querySelector('.siren-light').classList.remove('flashing');
            sirenPanel.style.background = 'rgba(16, 185, 129, 0.1)';
            sirenPanel.style.borderColor = 'rgba(16, 185, 129, 0.3)';
            sirenPanel.querySelector('h4').textContent = '危机已解除 / SAFETY RESTORED';
            sirenPanel.querySelector('h4').style.color = 'var(--success)';
            sirenPanel.querySelector('p').textContent = 'Simulation fully accomplished.';
        }

        this.progressFill.style.width = `100%`;
        
        // Calculate XP
        this.xpAwarded = this.score; // 1:1 score to XP conversion
        this.finalXPBoard.textContent = `+${this.xpAwarded} XP`;
        
        // Display completion overlay
        this.finishedOverlay.classList.remove('hidden');
    }
}

// Initialise the game
document.addEventListener('DOMContentLoaded', () => {
    if (typeof disasterScenarios !== 'undefined' && disasterScenarios.length > 0) {
        window.simulationGame = new SimulationGame(disasterScenarios);
    }
});

// Update progress and route to quiz
function updateAndNavigate() {
    if (window.simulationGame) {
        const xp = window.simulationGame.xpAwarded;
        const disasterName = window.location.pathname.split('/')[2].toLowerCase();
        
        // POST XP and progress updates
        fetch('/api/update_progress', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ disaster: disasterName, progress: 3, score: xp })
        }).then(() => {
            location.href = `/disasters/${window.location.pathname.split('/')[2]}/quiz`;
        });
    }
}
