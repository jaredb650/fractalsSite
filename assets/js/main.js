// ===================================
// FRACTALS - Main JavaScript
// ===================================

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', function() {
    initCursor();
    initParallax();
    initGlitchEffects();
    initIntersectionObserver();
    initEventHandlers();
    loadGalleryImages();
});

// Custom Cursor
function initCursor() {
    const cursor = document.createElement('div');
    cursor.innerHTML = `
        <svg width="80" height="80" viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
            <!-- Outer circle -->
            <circle cx="40" cy="40" r="35" fill="none" stroke="#dc2626" stroke-width="1.5" opacity="0.8"/>
            <!-- Inner circle -->
            <circle cx="40" cy="40" r="20" fill="none" stroke="#dc2626" stroke-width="1" opacity="0.6"/>
            <!-- Center dot -->
            <circle cx="40" cy="40" r="2" fill="#dc2626" opacity="0.9"/>
            <!-- Crosshairs -->
            <line x1="40" y1="5" x2="40" y2="15" stroke="#dc2626" stroke-width="1.5" opacity="0.8"/>
            <line x1="40" y1="65" x2="40" y2="75" stroke="#dc2626" stroke-width="1.5" opacity="0.8"/>
            <line x1="5" y1="40" x2="15" y2="40" stroke="#dc2626" stroke-width="1.5" opacity="0.8"/>
            <line x1="65" y1="40" x2="75" y2="40" stroke="#dc2626" stroke-width="1.5" opacity="0.8"/>
            <!-- Mil dots -->
            <circle cx="40" cy="25" r="1" fill="#dc2626" opacity="0.6"/>
            <circle cx="40" cy="55" r="1" fill="#dc2626" opacity="0.6"/>
            <circle cx="25" cy="40" r="1" fill="#dc2626" opacity="0.6"/>
            <circle cx="55" cy="40" r="1" fill="#dc2626" opacity="0.6"/>
        </svg>
    `;
    cursor.style.cssText = `
        position: fixed;
        width: 80px;
        height: 80px;
        pointer-events: none;
        transform: translate(-50%, -50%);
        transition: all 0.1s ease;
        z-index: 9998;
        mix-blend-mode: screen;
    `;
    document.body.appendChild(cursor);

    let mouseX = 0;
    let mouseY = 0;
    let cursorX = 0;
    let cursorY = 0;

    document.addEventListener('mousemove', (e) => {
        mouseX = e.clientX;
        mouseY = e.clientY;
    });

    // Smooth cursor animation
    function animateCursor() {
        cursorX += (mouseX - cursorX) * 0.1;
        cursorY += (mouseY - cursorY) * 0.1;
        
        cursor.style.left = cursorX + 'px';
        cursor.style.top = cursorY + 'px';
        
        requestAnimationFrame(animateCursor);
    }
    animateCursor();

    // Cursor interactions
    document.addEventListener('mousedown', () => {
        cursor.style.transform = 'translate(-50%, -50%) scale(0.8)';
    });

    document.addEventListener('mouseup', () => {
        cursor.style.transform = 'translate(-50%, -50%) scale(1)';
    });
}

// Parallax Scrolling
function initParallax() {
    const hero = document.querySelector('.hero');
    const smoke = document.querySelector('.smoke');
    
    window.addEventListener('scroll', () => {
        const scrolled = window.pageYOffset;
        hero.style.transform = `translateY(${scrolled * 0.5}px)`;
        smoke.style.transform = `translateY(${scrolled * -0.3}px)`;
    });
}

// Glitch Effects
function initGlitchEffects() {
    // Random logo glitch
    const logo = document.querySelector('.logo');
    setInterval(() => {
        logo.style.animation = 'none';
        setTimeout(() => {
            logo.style.animation = 'logoGlitch 10s infinite';
        }, 100);
    }, 8000);

    // Hover glitch on cards
    document.querySelectorAll('.event-card, .artist').forEach(element => {
        element.addEventListener('mouseenter', function() {
            this.style.animation = 'glitch 0.3s';
            setTimeout(() => {
                this.style.animation = '';
            }, 300);
        });
    });
}

// Intersection Observer for fade-in animations
function initIntersectionObserver() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                entry.target.classList.add('visible');
            }
        });
    }, observerOptions);

    // Apply to all sections except hero
    document.querySelectorAll('section').forEach((section, index) => {
        if (index > 0) {
            section.style.opacity = '0';
            section.style.transform = 'translateY(50px)';
            section.style.transition = 'all 1s ease';
            observer.observe(section);
        }
    });
}

// Event Handlers
function initEventHandlers() {
    // Event card clicks
    document.querySelectorAll('.event-card').forEach(card => {
        card.addEventListener('click', function() {
            const eventName = this.dataset.event;
            // Add your event handling logic here
        });
    });

    // Artist clicks
    document.querySelectorAll('.artist').forEach(artist => {
        artist.addEventListener('click', function() {
            const artistName = this.dataset.artist;
            console.log(`Artist clicked: ${artistName}`);
            // Add your artist handling logic here
        });
    });

    // Social links
    document.querySelectorAll('.social-link').forEach(link => {
        link.addEventListener('click', function(e) {
            if (this.getAttribute('href') === '#') {
                e.preventDefault();
                // Add your social link logic here
            }
        });
    });
}

// Load Gallery Images
function loadGalleryImages() {
    const galleryItems = document.querySelectorAll('.gallery-item');
    
    galleryItems.forEach((item, index) => {
        // Create placeholder image
        const img = document.createElement('img');
        img.src = `assets/images/gallery/crowd-${index + 1}.jpg`;
        img.alt = `Fractals Event ${index + 1}`;
        img.loading = 'lazy';
        
        // Add loading state
        item.classList.add('loading');
        
        // Handle successful load
        img.onload = function() {
            item.classList.remove('loading');
            item.classList.add('loaded');
        };
        
        // Add error handling with better placeholder
        img.onerror = function() {
            item.classList.remove('loading');
            item.classList.add('error');
            // Create a better placeholder
            this.style.display = 'none';
            const placeholder = document.createElement('div');
            placeholder.className = 'image-placeholder';
            placeholder.innerHTML = '<span>FRACTALS</span>';
            item.appendChild(placeholder);
        };
        
        item.appendChild(img);
    });
}