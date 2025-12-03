// Voice input functionality
let isRecording = false;
let recognition = null;

function initializeSpeechRecognition() {
    if ('webkitSpeechRecognition' in window) {
        recognition = new webkitSpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US';

        recognition.onstart = function() {
            isRecording = true;
            updateVoiceButton();
        };

        recognition.onend = function() {
            isRecording = false;
            updateVoiceButton();
        };

        recognition.onresult = function(event) {
            const transcript = event.results[0][0].transcript;
            document.querySelector('.chat-input').value = transcript;
        };

        recognition.onerror = function(event) {
            console.error('Speech recognition error:', event.error);
            isRecording = false;
            updateVoiceButton();
        };
    }
}

function toggleVoiceInput() {
    if (!recognition) {
        initializeSpeechRecognition();
    }

    if (recognition) {
        if (!isRecording) {
            recognition.start();
        } else {
            recognition.stop();
        }
    } else {
        alert('Speech recognition is not supported in your browser.');
    }
}

function updateVoiceButton() {
    const voiceButton = document.querySelector('.voice-button');
    if (voiceButton) {
        if (isRecording) {
            voiceButton.style.backgroundColor = 'var(--danger-color)';
            voiceButton.style.color = 'white';
            voiceButton.innerHTML = '<i class="fa fa-microphone-slash"></i>';
        } else {
            voiceButton.style.backgroundColor = '';
            voiceButton.style.color = 'var(--primary-color)';
            voiceButton.innerHTML = '<i class="fa fa-microphone"></i>';
        }
    }
}

// Clear chat functionality
function clearChat() {
    const chatMessages = document.getElementById('chatMessages');
    if (chatMessages) {
        chatMessages.innerHTML = `
            <div class="message">
                <div class="message-avatar">
                    <i class="fa fa-robot"></i>
                </div>
                <div class="message-content">
                    Hello! I'm your museum virtual guide. How can I assist you today?
                    <div class="message-time">Just now</div>
                </div>
            </div>
        `;
    }
}

// Handle quick action clicks
function handleQuickAction(action) {
    const input = document.querySelector('.chat-input');
    if (input) {
        input.value = action;
        input.form.submit();
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    // Initialize voice button listeners
    const voiceButton = document.querySelector('.voice-button');
    if (voiceButton) {
        voiceButton.addEventListener('click', toggleVoiceInput);
    }

    // Initialize quick action listeners
    const actionChips = document.querySelectorAll('.action-chip');
    actionChips.forEach(chip => {
        chip.addEventListener('click', () => {
            handleQuickAction(chip.textContent.trim());
        });
    });
});