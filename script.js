// ============================================
// MukhtarDev Portfolio — JavaScript
// ============================================

// === NAVBAR SCROLL EFFECT ===
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 50);
});

// === MOBILE MENU ===
const menuToggle = document.getElementById('menuToggle');
const navLinks = document.getElementById('navLinks');

menuToggle.addEventListener('click', () => {
    navLinks.classList.toggle('active');
    menuToggle.classList.toggle('active');
});

// Close menu on link click
navLinks.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => {
        navLinks.classList.remove('active');
        menuToggle.classList.remove('active');
    });
});

// === COUNTER ANIMATION ===
function animateCounters() {
    const counters = document.querySelectorAll('.stat-num');
    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute('data-count'));
        const duration = 2000;
        const start = 0;
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            counter.textContent = Math.round(start + (target - start) * eased);

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    });
}

// === INTERSECTION OBSERVER FOR ANIMATIONS ===
const observerOptions = {
    threshold: 0.2,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');

            // Trigger counter animation for hero stats
            if (entry.target.classList.contains('hero')) {
                setTimeout(animateCounters, 500);
            }
        }
    });
}, observerOptions);

// Observe elements
document.querySelectorAll('.hero, .service-card, .portfolio-card, .pricing-card, .step, .testimonial-card, .contact-wrapper').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(30px)';
    el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(el);
});

// Add visible class styles
const style = document.createElement('style');
style.textContent = `.visible { opacity: 1 !important; transform: translateY(0) !important; }`;
document.head.appendChild(style);

// Stagger service cards
document.querySelectorAll('.service-card').forEach((card, i) => {
    card.style.transitionDelay = `${i * 0.1}s`;
});

document.querySelectorAll('.portfolio-card').forEach((card, i) => {
    card.style.transitionDelay = `${i * 0.1}s`;
});

document.querySelectorAll('.pricing-card').forEach((card, i) => {
    card.style.transitionDelay = `${i * 0.1}s`;
});

document.querySelectorAll('.testimonial-card').forEach((card, i) => {
    card.style.transitionDelay = `${i * 0.1}s`;
});

document.querySelectorAll('.step').forEach((step, i) => {
    step.style.transitionDelay = `${i * 0.15}s`;
});

// === CONTACT FORM — Telegram ga yuborish ===
const BOT_TOKEN = '8472773932:AAHAVnAv52JUpssfCOdeN3iHem418xQ2qrk';
const ADMIN_CHAT_ID = '5779878238';

document.getElementById('contactForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const name = document.getElementById('formName').value;
    const contact = document.getElementById('formContact').value;
    const service = document.getElementById('formService').value;
    const message = document.getElementById('formMessage').value;

    const serviceNames = {
        'bot': '🤖 Telegram Bot',
        'site': '🌐 Web Sayt',
        'app': '📱 Web Ilova',
        'other': '📦 Boshqa'
    };

    const text = `📋 *Yangi buyurtma!*\n\n` +
        `👤 Ism: ${name}\n` +
        `📱 Kontakt: ${contact}\n` +
        `🔧 Xizmat: ${serviceNames[service] || 'Tanlanmagan'}\n` +
        `💬 Xabar: ${message || 'Yo\'q'}`;

    try {
        const btn = e.target.querySelector('button');
        btn.innerHTML = '<span>Yuborilmoqda...</span>';
        btn.disabled = true;

        await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chat_id: ADMIN_CHAT_ID,
                text: text,
                parse_mode: 'Markdown'
            })
        });

        btn.innerHTML = '<span>✅ Yuborildi!</span>';
        btn.style.background = 'linear-gradient(135deg, #43e97b, #38f9d7)';
        e.target.reset();

        setTimeout(() => {
            btn.innerHTML = '<span>Yuborish</span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>';
            btn.style.background = '';
            btn.disabled = false;
        }, 3000);
    } catch(err) {
        alert('Xatolik! Telegram orqali yozing: @Mukhtarvs');
    }
});

// === SMOOTH SCROLL ===
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});
