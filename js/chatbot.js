// SafetyBot AI Chat Interface Controller

class ChatbotController {
    constructor() {
        this.chatBody = document.getElementById('chatBody');
        this.inputField = document.getElementById('chatInputField');
        this.sendBtn = document.getElementById('sendMsgBtn');
        this.typingBubble = document.getElementById('typingBubble');
        
        this.init();
    }

    init() {
        this.scrollToBottom();
        
        if (this.sendBtn && this.inputField) {
            this.sendBtn.addEventListener('click', () => this.handleSendMessage());
            this.inputField.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.handleSendMessage();
                }
            });
        }
    }

    scrollToBottom() {
        if (this.chatBody) {
            this.chatBody.scrollTop = this.chatBody.scrollHeight;
        }
    }

    handleSendMessage() {
        const text = this.inputField.value.trim();
        if (!text) return;

        // Add user message to UI
        this.appendMessage('user', text);
        this.inputField.value = '';
        
        // Show typing indicator
        this.showTyping(true);
        this.scrollToBottom();

        // AJAX POST message to backend
        fetch('/chatbot/send', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        })
        .then(response => response.json())
        .then(data => {
            this.showTyping(false);
            if (data && data.response) {
                this.appendMessage('bot', data.response);
            } else {
                this.appendMessage('bot', "Apologies Cadet. I encountered a network tremor. Please ask again.");
            }
            this.scrollToBottom();
        })
        .catch(err => {
            console.error("Chat error: ", err);
            this.showTyping(false);
            this.appendMessage('bot', "Connection interrupted. Please verify your internet connection.");
            this.scrollToBottom();
        });
    }

    appendMessage(sender, text) {
        if (!this.chatBody || !this.typingBubble) return;

        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${sender}`;
        
        const icon = sender === 'user' ? 'fa-user' : 'fa-robot';
        
        bubble.innerHTML = `
            <div class="bubble-avatar"><i class="fa-solid ${icon}"></i></div>
            <div class="bubble-content">
                <p>${this.formatMessage(text)}</p>
                <span class="bubble-time">Just now</span>
            </div>
        `;

        // Insert before typing bubble to keep it at bottom
        this.chatBody.insertBefore(bubble, this.typingBubble);
    }

    // Quick formatting for line breaks or lists
    formatMessage(text) {
        return text.replace(/\n/g, '<br>').replace(/- (.*?)(<br>|$)/g, '• $1$2');
    }

    showTyping(show) {
        if (!this.typingBubble) return;
        if (show) {
            this.typingBubble.classList.remove('hidden');
        } else {
            this.typingBubble.classList.add('hidden');
        }
    }

    sendSuggestion(text) {
        if (this.inputField) {
            this.inputField.value = text;
            this.handleSendMessage();
        }
    }

    clearHistory() {
        if (confirm("Are you sure you want to delete your conversation history with SafetyBot?")) {
            fetch('/chatbot/clear', { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    // Clear all but default message and typing indicator
                    const bubbles = this.chatBody.querySelectorAll('.chat-bubble');
                    bubbles.forEach(b => {
                        if (b.id !== 'typingBubble') {
                            b.remove();
                        }
                    });
                    
                    // Re-add greeting
                    this.appendMessage('bot', "Chat logs cleared. Ask me a new disaster safety question!");
                    this.scrollToBottom();
                }
            });
        }
    }
}

// Initialise chatbot
document.addEventListener('DOMContentLoaded', () => {
    window.chatbot = new ChatbotController();
});

// Helper binds for html element clicks
function sendSuggestion(text) {
    if (window.chatbot) {
        window.chatbot.sendSuggestion(text);
    }
}

function clearChatHistory() {
    if (window.chatbot) {
        window.chatbot.clearHistory();
    }
}
