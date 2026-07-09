// Academy Examination Quiz controller

class QuizController {
    constructor() {
        this.currentQIndex = 0;
        this.totalQuestions = 10;
        this.answeredQuestions = new Set();
        this.timerSeconds = 300; // 5 minutes
        this.timerInterval = null;

        // DOM elements
        this.prevBtn = document.getElementById('prevQBtn');
        this.nextBtn = document.getElementById('nextQBtn');
        this.submitBtn = document.getElementById('submitQuizBtn');
        this.counterDisplay = document.getElementById('currentQCounter');
        this.timerDisplay = document.getElementById('quizCountdown');
        this.answersStatus = document.getElementById('quizAnswersStatus');

        this.init();
    }

    init() {
        this.setupNavigation();
        this.startTimer();
    }

    startTimer() {
        clearInterval(this.timerInterval);
        this.timerInterval = setInterval(() => {
            this.timerSeconds--;
            
            // Format minutes and seconds
            const mins = Math.floor(this.timerSeconds / 60);
            const secs = this.timerSeconds % 60;
            this.timerDisplay.textContent = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;

            // Pulse timer color red on last 30 seconds
            if (this.timerSeconds <= 30) {
                document.getElementById('quizTimerBox').style.background = 'rgba(239, 68, 68, 0.2)';
            }

            if (this.timerSeconds <= 0) {
                clearInterval(this.timerInterval);
                this.autoSubmitQuiz();
            }
        }, 1000);
    }

    setupNavigation() {
        if (this.nextBtn) {
            this.nextBtn.addEventListener('click', () => {
                if (this.currentQIndex < this.totalQuestions - 1) {
                    this.showQuestion(this.currentQIndex + 1);
                }
            });
        }

        if (this.prevBtn) {
            this.prevBtn.addEventListener('click', () => {
                if (this.currentQIndex > 0) {
                    this.showQuestion(this.currentQIndex - 1);
                }
            });
        }
    }

    showQuestion(index) {
        // Toggle question containers
        document.getElementById(`q-box-${this.currentQIndex}`).classList.add('hidden');
        document.getElementById(`q-box-${index}`).classList.remove('hidden');

        // Toggle grid active styles
        document.getElementById(`q-grid-${this.currentQIndex}`).classList.remove('active');
        document.getElementById(`q-grid-${index}`).classList.add('active');

        this.currentQIndex = index;

        // Update counter label
        this.counterDisplay.textContent = `Question ${index + 1} of ${this.totalQuestions}`;

        // Disable/enable navigation controls
        this.prevBtn.disabled = (index === 0);
        
        if (index === this.totalQuestions - 1) {
            this.nextBtn.classList.add('hidden');
            this.submitBtn.classList.remove('hidden');
        } else {
            this.nextBtn.classList.remove('hidden');
            this.submitBtn.classList.add('hidden');
        }
    }

    jumpToQuestion(index) {
        this.showQuestion(index);
    }

    markAnswered(index) {
        this.answeredQuestions.add(index);
        const gridCell = document.getElementById(`q-grid-${index}`);
        if (gridCell) {
            gridCell.classList.add('answered');
        }
        
        // Update stats status counter
        this.answersStatus.textContent = `${this.answeredQuestions.size}/${this.totalQuestions} Answered`;
    }

    autoSubmitQuiz() {
        if (window.alertsManager) {
            window.alertsManager.showToast("Time Out!", "Your examination period expired. Submitting answers.", "fire");
        }
        setTimeout(() => {
            document.getElementById('quizForm').submit();
        }, 2000);
    }
}

// Initialise exam controls
document.addEventListener('DOMContentLoaded', () => {
    window.quizController = new QuizController();
});

// Helper binds for radio actions
function markAnswered(index) {
    if (window.quizController) {
        window.quizController.markAnswered(index);
    }
}

function jumpToQuestion(index) {
    if (window.quizController) {
        window.quizController.jumpToQuestion(index);
    }
}
