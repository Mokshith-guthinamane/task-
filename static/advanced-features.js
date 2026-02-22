// Advanced Features JavaScript

// ============= LOADING SCREEN =============
window.addEventListener('load', () => {
    setTimeout(() => {
        const loadingScreen = document.getElementById('loading-screen');
        loadingScreen.style.opacity = '0';
        setTimeout(() => {
            loadingScreen.style.display = 'none';
        }, 500);
    }, 1500);
});

// ============= CONFETTI SYSTEM =============
const confettiCanvas = document.getElementById('confetti-canvas');
const confettiCtx = confettiCanvas ? confettiCanvas.getContext('2d') : null;

if (confettiCanvas && confettiCtx) {
    confettiCanvas.width = window.innerWidth;
    confettiCanvas.height = window.innerHeight;

    class Confetti {
        constructor() {
            this.x = Math.random() * confettiCanvas.width;
            this.y = -10;
            this.size = Math.random() * 8 + 4;
            this.speedY = Math.random() * 3 + 2;
            this.speedX = Math.random() * 2 - 1;
            this.color = ['#4f46e5', '#7c3aed', '#ec4899', '#10b981', '#f59e0b'][Math.floor(Math.random() * 5)];
            this.rotation = Math.random() * 360;
            this.rotationSpeed = Math.random() * 10 - 5;
        }

        update() {
            this.y += this.speedY;
            this.x += this.speedX;
            this.rotation += this.rotationSpeed;
            if (this.y > confettiCanvas.height) {
                this.y = -10;
                this.x = Math.random() * confettiCanvas.width;
            }
        }

        draw() {
            confettiCtx.save();
            confettiCtx.translate(this.x, this.y);
            confettiCtx.rotate(this.rotation * Math.PI / 180);
            confettiCtx.fillStyle = this.color;
            confettiCtx.fillRect(-this.size / 2, -this.size / 2, this.size, this.size);
            confettiCtx.restore();
        }
    }

    let confettiArray = [];
    let confettiActive = false;

    function launchConfetti(duration = 5000) {
        confettiActive = true;
        confettiArray = [];
        for (let i = 0; i < 150; i++) {
            confettiArray.push(new Confetti());
        }

        const animate = () => {
            if (!confettiActive) return;
            confettiCtx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
            confettiArray.forEach(confetti => {
                confetti.update();
                confetti.draw();
            });
            requestAnimationFrame(animate);
        };
        animate();

        setTimeout(() => {
            confettiActive = false;
            confettiCtx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
        }, duration);
    }

    window.launchConfetti = launchConfetti;
}

// ============= ACHIEVEMENT SYSTEM =============
const achievements = {
    first_interview: { title: "First Steps", desc: "Started your first interview!" },
    speed_demon: { title: "Speed Demon", desc: "Answered 5 questions quickly!" },
    perfectionist: { title: "Perfectionist", desc: "Scored 100%!" },
    persistent: { title: "Persistent", desc: "Completed 3 interviews!" },
    excellent: { title: "Excellence", desc: "Scored above 90%!" }
};

let unlockedAchievements = new Set();

function showAchievement(achievementKey) {
    if (unlockedAchievements.has(achievementKey)) return;
    unlockedAchievements.add(achievementKey);

    const achievement = achievements[achievementKey];
    const toast = document.getElementById('achievement-toast');
    const desc = document.getElementById('achievement-desc');

    desc.textContent = `${achievement.title}: ${achievement.desc}`;
    toast.classList.remove('hidden');
    toast.style.animation = 'slideInRight 0.5s ease-out';

    setTimeout(() => {
        toast.style.animation = 'slideOutRight 0.5s ease-out';
        setTimeout(() => {
            toast.classList.add('hidden');
        }, 500);
    }, 4000);
}

// ============= 3D TILT EFFECT =============
function add3DTilt(elements) {
    elements.forEach(el => {
        el.addEventListener('mousemove', (e) => {
            const rect = el.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            const centerX = rect.width / 2;
            const centerY = rect.height / 2;

            const rotateX = (y - centerY) / 10;
            const rotateY = (centerX - x) / 10;

            el.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateZ(10px)`;
        });

        el.addEventListener('mouseleave', () => {
            el.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateZ(0px)';
        });
    });
}

// Apply to stat cards and setup card
setTimeout(() => {
    const tiltElements = document.querySelectorAll('.stat-card, .setup-card, .glass-card');
    add3DTilt(tiltElements);
}, 1000);

// ============= SCROLL ANIMATIONS =============
function initScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    const animatedElements = document.querySelectorAll('.form-group, .stat-card, .review-item');
    animatedElements.forEach(el => {
        el.style.opacity = '0';
        observer.observe(el);
    });
}

// ============= TYPING ANIMATION =============
function typeMessage(element, text, speed = 30) {
    return new Promise((resolve) => {
        let i = 0;
        element.textContent = '';

        const typingIndicator = document.createElement('span');
        typingIndicator.className = 'typing-indicator';
        typingIndicator.innerHTML = '<span></span><span></span><span></span>';
        element.appendChild(typingIndicator);

        setTimeout(() => {
            typingIndicator.remove();

            const typeChar = () => {
                if (i < text.length) {
                    element.textContent += text.charAt(i);
                    i++;
                    setTimeout(typeChar, speed);
                } else {
                    resolve();
                }
            };
            typeChar();
        }, 500);
    });
}

// ============= VOICE VISUALIZATION =============
function startVoiceVisualization() {
    const visualizer = document.getElementById('voice-visualizer');
    const bars = visualizer.querySelectorAll('.wave-bar');

    visualizer.classList.remove('hidden');

    const animateBars = () => {
        bars.forEach((bar, index) => {
            const height = Math.random() * 100 + 20;
            bar.style.height = `${height}%`;
            bar.style.animationDelay = `${index * 0.1}s`;
        });

        if (!visualizer.classList.contains('hidden')) {
            setTimeout(animateBars, 100);
        }
    };

    animateBars();
}

function stopVoiceVisualization() {
    const visualizer = document.getElementById('voice-visualizer');
    visualizer.classList.add('hidden');
}

// ============= PROGRESS TRACKING =============
let interviewProgress = {
    total: 0,
    current: 0
};

function updateProgress(current, total) {
    interviewProgress.current = current;
    interviewProgress.total = total;

    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    const progressContainer = document.getElementById('interview-progress');

    if (total > 0) {
        progressContainer.classList.remove('hidden');
        const percentage = (current / total) * 100;
        progressBar.style.width = `${percentage}%`;
        progressText.textContent = `${current} / ${total}`;
    }
}

function hideProgress() {
    document.getElementById('interview-progress').classList.add('hidden');
}

// ============= KEYBOARD SHORTCUTS =============
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + Enter to send message
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const sendBtn = document.getElementById('send-btn');
        if (sendBtn && !sendBtn.disabled) {
            sendBtn.click();
        }
    }

    // Escape to stop recording
    if (e.key === 'Escape') {
        const micBtn = document.getElementById('mic-btn');
        if (micBtn && micBtn.classList.contains('listening')) {
            micBtn.click();
        }
    }
});

// Export functions for use in main script
window.typeMessage = typeMessage;
window.startVoiceVisualization = startVoiceVisualization;
window.stopVoiceVisualization = stopVoiceVisualization;
window.updateProgress = updateProgress;
window.hideProgress = hideProgress;
window.showAchievement = showAchievement;
window.initScrollAnimations = initScrollAnimations;
