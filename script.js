// ============================================
// MukhtarDev Portfolio — Ultimate JavaScript
// ============================================

// === CURSOR GLOW EFFECT ===
const cursorGlow = document.getElementById('cursorGlow');
if (window.innerWidth > 768) {
    document.addEventListener('mousemove', (e) => {
        cursorGlow.style.left = e.clientX + 'px';
        cursorGlow.style.top = e.clientY + 'px';
    });
}

// === PARTICLES ANIMATION ===
const canvas = document.getElementById('particlesCanvas');
const ctx = canvas.getContext('2d');

function resizeCanvas() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
}
resizeCanvas();
window.addEventListener('resize', resizeCanvas);

class Particle {
    constructor() {
        this.reset();
    }
    reset() {
        this.x = Math.random() * canvas.width;
        this.y = Math.random() * canvas.height;
        this.size = Math.random() * 2 + 0.5;
        this.speedX = (Math.random() - 0.5) * 0.5;
        this.speedY = (Math.random() - 0.5) * 0.5;
        this.opacity = Math.random() * 0.5 + 0.1;
        this.hue = Math.random() > 0.5 ? 245 : 280; // purple - blue range
    }
    update() {
        this.x += this.speedX;
        this.y += this.speedY;
        if (this.x < 0 || this.x > canvas.width) this.speedX *= -1;
        if (this.y < 0 || this.y > canvas.height) this.speedY *= -1;
    }
    draw() {
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fillStyle = `hsla(${this.hue}, 70%, 70%, ${this.opacity})`;
        ctx.fill();
    }
}

const particles = [];
const particleCount = Math.min(80, Math.floor(window.innerWidth / 15));
for (let i = 0; i < particleCount; i++) {
    particles.push(new Particle());
}

function connectParticles() {
    for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
            const dx = particles[i].x - particles[j].x;
            const dy = particles[i].y - particles[j].y;
            const dist = Math.sqrt(dx * dx + dy * dy);
            if (dist < 150) {
                ctx.beginPath();
                ctx.strokeStyle = `rgba(108, 99, 255, ${0.08 * (1 - dist / 150)})`;
                ctx.lineWidth = 0.5;
                ctx.moveTo(particles[i].x, particles[i].y);
                ctx.lineTo(particles[j].x, particles[j].y);
                ctx.stroke();
            }
        }
    }
}

function animateParticles() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    particles.forEach(p => {
        p.update();
        p.draw();
    });
    connectParticles();
    requestAnimationFrame(animateParticles);
}
animateParticles();

// === NAVBAR SCROLL EFFECT ===
const navbar = document.getElementById('navbar');
const backToTop = document.getElementById('backToTop');

window.addEventListener('scroll', () => {
    const scrollY = window.scrollY;
    navbar.classList.toggle('scrolled', scrollY > 50);

    // Back to top button
    if (backToTop) {
        backToTop.classList.toggle('visible', scrollY > 600);
    }
});

// Back to top click
if (backToTop) {
    backToTop.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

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

// === TYPING EFFECT ===
// === TYPING EFFECT ===
const typingElement = document.getElementById('typingText');
let roles = [
    'Web Dasturchiman 💻',
    'Bot Yaratuvchiman 🤖',
    'Frilanserman 🚀',
    'Dizaynerman 🎨',
    'Full-Stack Devman ⚡'
];
let roleIndex = 0;
let charIndex = 0;
let isDeleting = false;
let typeSpeed = 100;
let typeTimeout;

function typeEffect() {
    const currentRole = roles[roleIndex];

    if (isDeleting) {
        typingElement.textContent = currentRole.substring(0, charIndex - 1);
        charIndex--;
        typeSpeed = 50;
    } else {
        typingElement.textContent = currentRole.substring(0, charIndex + 1);
        charIndex++;
        typeSpeed = 100;
    }

    if (!isDeleting && charIndex === currentRole.length) {
        isDeleting = true;
        typeSpeed = 2000; // Pause before deleting
    } else if (isDeleting && charIndex === 0) {
        isDeleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
        typeSpeed = 500; // Pause before typing next
    }

    typeTimeout = setTimeout(typeEffect, typeSpeed);
}

typeEffect();

// Update roles for language switcher
window.updateTypingRoles = (lang) => {
    if (lang === 'ru') {
        roles = [
            'Веб-разработчик 💻',
            'Создатель ботов 🤖',
            'Фрилансер 🚀',
            'Дизайнер 🎨',
            'Full-Stack Dev ⚡'
        ];
    } else {
        roles = [
            'Web Dasturchiman 💻',
            'Bot Yaratuvchiman 🤖',
            'Frilanserman 🚀',
            'Dizaynerman 🎨',
            'Full-Stack Devman ⚡'
        ];
    }
    // Reset typing
    clearTimeout(typeTimeout);
    roleIndex = 0;
    charIndex = 0;
    isDeleting = false;
    typeEffect();
};

// === COUNTER ANIMATION ===
function animateCounters() {
    const counters = document.querySelectorAll('.stat-num');
    counters.forEach(counter => {
        if (counter.dataset.animated) return;
        counter.dataset.animated = true;

        const target = parseInt(counter.getAttribute('data-count'));
        const duration = 2500;
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            // Ease out cubic
            const eased = 1 - Math.pow(1 - progress, 4);
            counter.textContent = Math.round(target * eased);

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    });
}

// === INTERSECTION OBSERVER FOR ANIMATIONS ===
const observerOptions = {
    threshold: 0.15,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');

            // Trigger counter animation for hero stats
            if (entry.target.classList.contains('hero')) {
                setTimeout(animateCounters, 600);
            }
        }
    });
}, observerOptions);

// Observe elements
const animateElements = document.querySelectorAll(
    '.hero, .service-card, .portfolio-card, .pricing-card, .step, .testimonial-card, .contact-wrapper, .tech-item, .faq-item, .cta-content'
);

animateElements.forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(30px)';
    el.style.transition = 'opacity 0.7s ease, transform 0.7s ease';
    observer.observe(el);
});

// Add visible class styles
const style = document.createElement('style');
style.textContent = `.visible { opacity: 1 !important; transform: translateY(0) !important; }`;
document.head.appendChild(style);

// Stagger animations
function staggerElements(selector, delay = 0.1) {
    document.querySelectorAll(selector).forEach((el, i) => {
        el.style.transitionDelay = `${i * delay}s`;
    });
}

staggerElements('.service-card', 0.12);
staggerElements('.portfolio-card', 0.1);
staggerElements('.pricing-card', 0.12);
staggerElements('.testimonial-card', 0.1);
staggerElements('.step', 0.15);
staggerElements('.tech-item', 0.08);
staggerElements('.faq-item', 0.08);

// === FAQ ACCORDION ===
document.querySelectorAll('.faq-item').forEach(item => {
    const question = item.querySelector('.faq-question');
    const answer = item.querySelector('.faq-answer');

    question.addEventListener('click', () => {
        const isActive = item.classList.contains('active');

        // Close all FAQ items
        document.querySelectorAll('.faq-item').forEach(faq => {
            faq.classList.remove('active');
            faq.querySelector('.faq-answer').style.maxHeight = '0';
            faq.querySelector('.faq-question').setAttribute('aria-expanded', 'false');
        });

        // Open clicked item if it wasn't active
        if (!isActive) {
            item.classList.add('active');
            answer.style.maxHeight = answer.scrollHeight + 'px';
            question.setAttribute('aria-expanded', 'true');
        }
    });
});

// === CONTACT FORM — Telegram ga yuborish ===
const BOT_TOKEN = '7304973961:AAFloJ89O91fzSbkSvLLtNDQhuzir2FBhtY';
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
        `👤 *Ism:* ${name}\n` +
        `📱 *Kontakt:* ${contact}\n` +
        `🔧 *Xizmat:* ${serviceNames[service] || 'Tanlanmagan'}\n` +
        `💬 *Xabar:* ${message || 'Yo\'q'}\n\n` +
        `🕐 *Vaqt:* ${new Date().toLocaleString('uz-UZ')}`;

    const btn = document.getElementById('submitBtn');

    try {
        btn.innerHTML = '<span class="btn-loading">⏳ Yuborilmoqda...</span>';
        btn.disabled = true;
        btn.style.opacity = '0.7';

        const response = await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chat_id: ADMIN_CHAT_ID,
                text: text,
                parse_mode: 'Markdown'
            })
        });

        if (response.ok) {
            btn.innerHTML = '<span>✅ Muvaffaqiyatli yuborildi!</span>';
            btn.style.background = 'linear-gradient(135deg, #43e97b, #38f9d7)';
            btn.style.opacity = '1';
            e.target.reset();

            // Success animation
            showNotification('✅ Xabaringiz yuborildi! Tez orada bog\'lanamiz.');
        } else {
            throw new Error('Failed');
        }

        setTimeout(() => {
            btn.innerHTML = '<span>Yuborish</span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>';
            btn.style.background = '';
            btn.disabled = false;
            btn.style.opacity = '1';
        }, 3000);
    } catch (err) {
        btn.innerHTML = '<span>❌ Xatolik yuz berdi</span>';
        btn.style.background = 'linear-gradient(135deg, #f5576c, #ff6b6b)';
        btn.style.opacity = '1';

        showNotification('❌ Xatolik! Telegram orqali yozing: @Mukhtarv');

        setTimeout(() => {
            btn.innerHTML = '<span>Yuborish</span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>';
            btn.style.background = '';
            btn.disabled = false;
            btn.style.opacity = '1';
        }, 3000);
    }
});

// === NOTIFICATION SYSTEM ===
function showNotification(message) {
    // Remove existing notification
    const existing = document.querySelector('.notification');
    if (existing) existing.remove();

    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.innerHTML = message;

    Object.assign(notification.style, {
        position: 'fixed',
        top: '20px',
        right: '20px',
        background: 'rgba(18, 18, 46, 0.95)',
        backdropFilter: 'blur(20px)',
        color: '#fff',
        padding: '16px 28px',
        borderRadius: '14px',
        fontSize: '15px',
        fontWeight: '500',
        fontFamily: 'Inter, sans-serif',
        zIndex: '10000',
        border: '1px solid rgba(108, 99, 255, 0.2)',
        boxShadow: '0 20px 60px rgba(0, 0, 0, 0.4)',
        animation: 'slideInRight 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
        maxWidth: '400px'
    });

    document.body.appendChild(notification);

    // Add animation keyframes
    if (!document.querySelector('#notifStyles')) {
        const notifStyle = document.createElement('style');
        notifStyle.id = 'notifStyles';
        notifStyle.textContent = `
            @keyframes slideInRight {
                from { opacity: 0; transform: translateX(100px); }
                to { opacity: 1; transform: translateX(0); }
            }
            @keyframes slideOutRight {
                from { opacity: 1; transform: translateX(0); }
                to { opacity: 0; transform: translateX(100px); }
            }
        `;
        document.head.appendChild(notifStyle);
    }

    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.4s cubic-bezier(0.4, 0, 0.2, 1) forwards';
        setTimeout(() => notification.remove(), 400);
    }, 4000);
}

// === SMOOTH SCROLL ===
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

// === AUTO YEAR ===
const yearEl = document.getElementById('currentYear');
if (yearEl) yearEl.textContent = new Date().getFullYear();

// === TILT EFFECT ON CARDS ===
if (window.innerWidth > 768) {
    document.querySelectorAll('[data-tilt]').forEach(card => {
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            const rotateX = (y - centerY) / 20;
            const rotateY = (centerX - x) / 20;
            card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-10px)`;
        });

        card.addEventListener('mouseleave', () => {
            card.style.transform = '';
        });
    });
}

// === NAVBAR ACTIVE LINK HIGHLIGHT ===
const sections = document.querySelectorAll('section[id]');
window.addEventListener('scroll', () => {
    const scrollPos = window.scrollY + 100;

    sections.forEach(section => {
        const top = section.offsetTop;
        const height = section.offsetHeight;
        const id = section.getAttribute('id');
        const link = document.querySelector(`.nav-links a[href="#${id}"]`);

        if (link) {
            if (scrollPos >= top && scrollPos < top + height) {
                link.style.color = '#6c63ff';
            } else {
                link.style.color = '';
            }
        }
    });
});

// === PRELOADER HIDE ===
window.addEventListener('load', () => {
    document.body.style.opacity = '1';
});

console.log('⚡ MukhtarDev Portfolio loaded successfully!');

// === LANGUAGE SWITCHER LOGIC ===
const translations = {
    uz: {
        nav_services: "Xizmatlar",
        nav_tech: "Texnologiyalar",
        nav_portfolio: "Ishlarim",
        nav_pricing: "Narxlar",
        nav_faq: "FAQ",
        nav_contact: "Bog'lanish",
        hero_badge: "🚀 Yangi mijozlar uchun 20% chegirma",
        hero_subtitle: "Professional <strong>web saytlar</strong>, <strong>Telegram botlar</strong> va <strong>dasturlar</strong> yarataman. Tez, sifatli va arzon.",

        // Add more keys as needed...
        hero_btn_order: "Buyurtma berish",
        hero_btn_portfolio: "Ishlarimni ko'rish",
        hero_stats_projects: "Loyihalar",
        hero_stats_clients: "Mijozlar",
        hero_stats_exp: "Yillik tajriba",
        hero_stats_sat: "Mamnuniyat"
    },
    ru: {
        nav_services: "Услуги",
        nav_tech: "Технологии",
        nav_portfolio: "Портфолио",
        nav_pricing: "Цены",
        nav_faq: "FAQ",
        nav_contact: "Контакты",
        hero_badge: "🚀 Скидка 20% для новых клиентов",
        hero_subtitle: "Создаю профессиональные <strong>веб-сайты</strong>, <strong>Telegram боты</strong> и <strong>программы</strong>. Быстро, качественно и недорого.",

        hero_btn_order: "Оставить заявку",
        hero_btn_portfolio: "Мои работы",
        hero_stats_projects: "Проектов",
        hero_stats_clients: "Клиентов",
        hero_stats_exp: "Лет опыта",
        hero_stats_sat: "Довольных"
    }
};

const langBtns = document.querySelectorAll('.lang-btn');
const langElements = document.querySelectorAll('[data-i18n]');

langBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        // Active class update
        langBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        const lang = btn.getAttribute('data-lang');
        updateLanguage(lang);

        // Update html lang attribute
        document.documentElement.lang = lang;

        // Save preference
        localStorage.setItem('preferred_lang', lang);
    });
});

function updateLanguage(lang) {
    // Update simple text
    langElements.forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (translations[lang] && translations[lang][key]) {
            el.innerHTML = translations[lang][key];
        }
    });

    // Update typing effect
    if (window.updateTypingRoles) {
        window.updateTypingRoles(lang);
    }
}

// Load saved language
const savedLang = localStorage.getItem('preferred_lang');
if (savedLang) {
    const btn = document.querySelector(`.lang-btn[data-lang="${savedLang}"]`);
    if (btn) btn.click();
}
