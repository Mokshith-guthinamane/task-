document.addEventListener('DOMContentLoaded', () => {
    const startBtn = document.getElementById('start-btn');
    const sendBtn = document.getElementById('send-btn');
    const userInput = document.getElementById('user-input');
    const setupPanel = document.getElementById('setup-panel');
    const chatPanel = document.getElementById('chat-panel');
    const resultsPanel = document.getElementById('results-panel');
    const chatWindow = document.getElementById('chat-window');
    const jobFieldSelect = document.getElementById('job-field');
    const micBtn = document.getElementById('mic-btn');

    // Speech Recognition Setup
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition = null;

    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.lang = 'en-US';
        recognition.interimResults = false;

        recognition.onstart = () => {
            micBtn.classList.add('listening');
            micBtn.style.backgroundColor = '#fee2e2';
            userInput.placeholder = "Listening...";
            if (window.startVoiceVisualization) {
                window.startVoiceVisualization();
            }
        };

        recognition.onend = () => {
            micBtn.classList.remove('listening');
            micBtn.style.backgroundColor = '';
            userInput.placeholder = "Type your answer...";
            if (window.stopVoiceVisualization) {
                window.stopVoiceVisualization();
            }
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            userInput.value = transcript;
            userInput.focus();
        };

        recognition.onerror = (event) => {
            console.error('Speech recognition error', event.error);
            micBtn.classList.remove('listening');
            micBtn.style.backgroundColor = '';
            userInput.placeholder = "Type your answer...";

            if (event.error === 'not-allowed') {
                alert("Microphone access denied. Please allow microphone permissions in your browser settings.");
            } else if (event.error === 'no-speech') {
                // Ignore no-speech errors, just reset
                console.log("No speech detected");
            } else {
                alert("Microphone error: " + event.error);
            }
        };

        micBtn.addEventListener('click', () => {
            try {
                if (micBtn.classList.contains('listening')) {
                    recognition.stop();
                } else {
                    recognition.start();
                }
            } catch (err) {
                console.error("Mic Error:", err);
                recognition.stop();
            }
        });
    } else {
        micBtn.style.display = 'none';
        console.log('Web Speech API not supported');
    }

    // Start Interview
    startBtn.addEventListener('click', async () => {
        const jobField = jobFieldSelect.value;
        const resumeFile = document.getElementById('resume').files[0];

        if (!jobField) {
            alert('Please select a job role.');
            return;
        }

        try {
            const response = await fetch('/start_interview', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ job_field: jobField })
            });

            if (response.ok) {
                const data = await response.json();
                setupPanel.classList.add('hidden');
                chatPanel.classList.remove('hidden');

                // Show achievement for first interview
                if (window.showAchievement) {
                    window.showAchievement('first_interview');
                }

                // Start timer
                startTimer();

                // Add first message with typing animation
                const messageRow = document.createElement('div');
                messageRow.classList.add('message-row', 'bot');

                const avatar = document.createElement('img');
                avatar.classList.add('avatar');
                avatar.src = '/static/bot.svg';

                const bubble = document.createElement('div');
                bubble.classList.add('message-bubble');

                messageRow.appendChild(avatar);
                messageRow.appendChild(bubble);
                chatWindow.appendChild(messageRow);

                if (window.typeMessage) {
                    await window.typeMessage(bubble, data.first_message);
                } else {
                    bubble.textContent = data.first_message;
                }

                chatWindow.scrollTop = chatWindow.scrollHeight;
            } else {
                alert('Error starting interview. Please try again.');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred.');
        }
    });

    // Send Message
    async function sendMessage() {
        const message = userInput.value.trim();
        if (!message) return;

        addMessage(message, 'user');
        userInput.value = '';

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            });

            if (response.ok) {
                const data = await response.json();

                if (data.message) {
                    // Create bot message with typing animation
                    const messageRow = document.createElement('div');
                    messageRow.classList.add('message-row', 'bot');

                    const avatar = document.createElement('img');
                    avatar.classList.add('avatar');
                    avatar.src = '/static/bot.svg';

                    const bubble = document.createElement('div');
                    bubble.classList.add('message-bubble');

                    messageRow.appendChild(avatar);
                    messageRow.appendChild(bubble);
                    chatWindow.appendChild(messageRow);

                    if (window.typeMessage) {
                        await window.typeMessage(bubble, data.message);
                    } else {
                        bubble.textContent = data.message;
                    }

                    chatWindow.scrollTop = chatWindow.scrollHeight;
                }

                if (data.next_step === 'end') {
                    setTimeout(() => showResults(data.results), 2000);
                }
            } else {
                addMessage("Sorry, I encountered an error.", 'bot');
            }
        } catch (error) {
            console.error('Error:', error);
            addMessage("Sorry, I couldn't reach the server.", 'bot');
        }
    }

    sendBtn.addEventListener('click', sendMessage);

    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    function addMessage(text, sender) {
        const messageRow = document.createElement('div');
        messageRow.classList.add('message-row');
        messageRow.classList.add(sender);

        const avatar = document.createElement('img');
        avatar.classList.add('avatar');
        avatar.classList.add(sender);
        avatar.alt = sender;
        avatar.src = sender === 'bot' ? '/static/bot.svg' : '/static/user.svg';

        const bubble = document.createElement('div');
        bubble.classList.add('message-bubble');
        bubble.textContent = text;

        if (sender === 'user') {
            messageRow.appendChild(bubble);
            messageRow.appendChild(avatar);
        } else {
            // For Bot, use the same Logo/Avatar
            messageRow.appendChild(avatar);
            messageRow.appendChild(bubble);
        }

        chatWindow.appendChild(messageRow);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    function showResults(results) {
        setupPanel.classList.add('hidden');
        chatPanel.classList.add('hidden');
        resultsPanel.classList.remove('hidden');

        // Update header badges
        const jobField = jobFieldSelect.value || 'Interview';
        document.getElementById('result-role').textContent = jobField;
        document.getElementById('result-date').textContent = new Date().toLocaleDateString();

        // Calculate percentage
        const percentage = Math.round((results.score / results.total) * 100);

        // Launch confetti for high scores
        if (percentage >= 90 && window.launchConfetti) {
            window.launchConfetti(6000);
        }

        // Show achievements
        if (percentage === 100 && window.showAchievement) {
            window.showAchievement('perfectionist');
        } else if (percentage >= 90 && window.showAchievement) {
            window.showAchievement('excellent');
        }

        // Update score percentage text
        document.getElementById('score-percentage').textContent = `${percentage}%`;
        document.getElementById('score-points').textContent = `${results.score} / ${results.total}`;

        // Animate the circular progress
        const circumference = 2 * Math.PI * 90; // radius = 90
        const offset = circumference - (percentage / 100) * circumference;

        setTimeout(() => {
            const circle = document.getElementById('score-circle');
            circle.style.strokeDasharray = `${circumference} ${circumference}`;
            circle.style.strokeDashoffset = offset;
        }, 100);

        // Update grade
        const gradeEl = document.getElementById('score-grade');
        if (percentage >= 90) {
            gradeEl.textContent = '🌟 Excellent';
            gradeEl.style.color = '#10b981';
        } else if (percentage >= 75) {
            gradeEl.textContent = '✨ Very Good';
            gradeEl.style.color = '#4f46e5';
        } else if (percentage >= 60) {
            gradeEl.textContent = '👍 Good';
            gradeEl.style.color = '#6366f1';
        } else if (percentage >= 40) {
            gradeEl.textContent = '📈 Fair';
            gradeEl.style.color = '#f59e0b';
        } else {
            gradeEl.textContent = '💪 Keep Practicing';
            gradeEl.style.color = '#ef4444';
        }

        // Update Report buttons if available
        const downloadBtn = document.getElementById('download-report-btn');
        const viewDetailsBtn = document.getElementById('view-details-btn');

        if (results.report_available && results.report_id) {
            if (downloadBtn) {
                downloadBtn.onclick = () => window.location.href = `/download_report/${results.report_id}`;
                downloadBtn.style.display = 'flex';
            }
            if (viewDetailsBtn) {
                viewDetailsBtn.onclick = () => window.location.href = `/view_report/${results.report_id}`;
                viewDetailsBtn.style.display = 'flex';
            }
        } else {
            if (downloadBtn) downloadBtn.style.display = 'none';
            if (viewDetailsBtn) viewDetailsBtn.style.display = 'none';
        }

        // Calculate insights
        const totalQuestions = results.history.filter(h => h.type === 'question').length;
        const strongAnswers = results.history.filter(h => h.score >= 7).length;
        const needsImprovement = results.history.filter(h => h.score < 5).length;

        document.getElementById('total-q').textContent = totalQuestions;
        document.getElementById('correct-q').textContent = strongAnswers;
        document.getElementById('improve-q').textContent = needsImprovement;

        // Populate detailed feedback
        const feedbackDetails = document.getElementById('feedback-details');
        feedbackDetails.innerHTML = '';

        results.history.forEach((item, index) => {
            const itemDiv = document.createElement('div');
            itemDiv.classList.add('review-item');

            let qScore = item.score;
            if (qScore >= 8) itemDiv.classList.add('correct-high');
            else if (qScore >= 5) itemDiv.classList.add('correct-mid');
            else itemDiv.classList.add('correct-low');

            let content = '';
            if (item.type === 'intro') {
                content = `
                    <div class="q-text">🎤 Introduction Phase <span style="font-size:0.9em; opacity:0.7;">(${item.score}/10)</span></div>
                    <div class="ans-label">Your Response:</div>
                    <div class="user-ans">${item.user_input}</div>
                    <div class="ans-label">Feedback:</div>
                    <div class="model-ans" style="color: #10b981;">${item.feedback}</div>
                `;
            } else {
                content = `
                    <div class="q-text">Q${index}: ${item.question} <span style="font-size:0.9em; opacity:0.7;">(${item.score}/10)</span></div>
                    <div class="ans-label">Your Answer:</div>
                    <div class="user-ans">${item.user_answer}</div>
                    <div class="ans-label">Model Answer:</div>
                    <div class="model-ans">${item.model_answer}</div>
                    <div class="ans-label">Feedback:</div>
                    <div style="font-style: italic; color: #94a3b8;">${item.feedback}</div>
                `;
            }
            itemDiv.innerHTML = content;
            feedbackDetails.appendChild(itemDiv);
        });
    }
    // Feature Tour Logic
    const tourModal = document.getElementById('tour-modal');
    const showTourBtn = document.getElementById('show-tour-btn');
    const closeTourBtn = document.getElementById('close-tour');
    const nextTourBtn = document.getElementById('next-tour-btn');
    const slides = document.querySelectorAll('.tour-slide');
    const dots = document.querySelectorAll('.tour-dot');
    let currentSlide = 0;

    function updateTour() {
        slides.forEach((s, i) => s.classList.toggle('hidden', i !== currentSlide));
        dots.forEach((d, i) => d.classList.toggle('active', i !== currentSlide));

        if (currentSlide === slides.length - 1) {
            nextTourBtn.textContent = "Start Interview Now";
            nextTourBtn.style.background = 'var(--secondary-color)';
        } else {
            nextTourBtn.textContent = "Next Feature →";
            nextTourBtn.style.background = '';
        }
    }

    if (showTourBtn && tourModal) {
        showTourBtn.addEventListener('click', () => {
            currentSlide = 0;
            updateTour();
            tourModal.classList.remove('hidden');
        });

        const closeTour = () => tourModal.classList.add('hidden');
        closeTourBtn.addEventListener('click', closeTour);

        nextTourBtn.addEventListener('click', () => {
            if (currentSlide < slides.length - 1) {
                currentSlide++;
                updateTour();
            } else {
                closeTour();
                // Trigger Start Journey
                document.getElementById('get-started-btn').click();
            }
        });

        tourModal.addEventListener('click', (e) => {
            if (e.target === tourModal) closeTour();
        });
    }

    // About Modal Logic
    const aboutModal = document.getElementById('about-modal');
    const aboutBtn = document.getElementById('about-btn');
    const closeAboutBtn = document.getElementById('close-about');

    if (aboutBtn && aboutModal) {
        aboutBtn.addEventListener('click', () => {
            aboutModal.classList.remove('hidden');
        });

        const closeAbout = () => aboutModal.classList.add('hidden');
        closeAboutBtn.addEventListener('click', closeAbout);

        aboutModal.addEventListener('click', (e) => {
            if (e.target === aboutModal) closeAbout();
        });
    }

    // --- Authentication Logic ---
    const authModal = document.getElementById('auth-modal');
    const signinBtn = document.getElementById('signin-btn');
    const closeAuthBtn = document.getElementById('close-auth');
    const authTabs = document.querySelectorAll('.auth-tab');
    const authForms = document.querySelectorAll('.auth-form');
    const loginForm = document.getElementById('login-form');
    const registerForm = document.getElementById('register-form');
    const authError = document.getElementById('auth-error');
    const authControls = document.getElementById('auth-controls');
    const userControls = document.getElementById('user-controls');
    const userDisplay = document.getElementById('user-display');

    function updateAuthUI(user) {
        if (user) {
            if (authControls) authControls.classList.add('hidden');
            if (userControls) userControls.classList.remove('hidden');
            if (userDisplay) userDisplay.innerHTML = `Welcome, <strong>${user}</strong>`;
        } else {
            if (authControls) authControls.classList.remove('hidden');
            if (userControls) userControls.classList.add('hidden');
        }
    }

    async function checkAuthStatus() {
        try {
            const res = await fetch('/api/user_status');
            const data = await res.json();
            if (data.logged_in) {
                updateAuthUI(data.username);
            }
        } catch (e) { console.error("Auth check failed", e); }
    }

    // Tab Switching
    authTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const target = tab.dataset.tab;
            authTabs.forEach(t => t.classList.toggle('active', t === tab));
            authForms.forEach(f => f.classList.toggle('hidden', f.id !== `${target}-form`));
            authError.classList.add('hidden');
        });
    });

    // Switch links
    document.querySelectorAll('[data-switch]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const target = link.dataset.switch;
            const tabToClick = document.querySelector(`.auth-tab[data-tab="${target}"]`);
            if (tabToClick) tabToClick.click();
        });
    });

    if (signinBtn && authModal) {
        signinBtn.addEventListener('click', () => {
            authModal.classList.remove('hidden');
            if (authTabs[0]) authTabs[0].click(); // Default to login
        });

        const closeAuth = () => authModal.classList.add('hidden');
        if (closeAuthBtn) closeAuthBtn.addEventListener('click', closeAuth);

        authModal.addEventListener('click', (e) => {
            if (e.target === authModal) closeAuth();
        });

        // Form Submissions
        if (loginForm) {
            loginForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const username = document.getElementById('login-username').value;
                const password = document.getElementById('login-password').value;

                try {
                    const res = await fetch('/login', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ username, password })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        updateAuthUI(data.user);
                        closeAuth();
                        location.reload();
                    } else {
                        authError.textContent = data.error;
                        authError.classList.remove('hidden');
                    }
                } catch (err) { authError.textContent = "Server error. Try again."; }
            });
        }

        if (registerForm) {
            registerForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const username = document.getElementById('reg-username').value;
                const email = document.getElementById('reg-email').value;
                const password = document.getElementById('reg-password').value;

                try {
                    const res = await fetch('/register', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ username, email, password })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        updateAuthUI(data.user);
                        closeAuth();
                        location.reload();
                    } else {
                        authError.textContent = data.error;
                        authError.classList.remove('hidden');
                    }
                } catch (err) { authError.textContent = "Server error. Try again."; }
            });
        }
    }

    checkAuthStatus();
});
