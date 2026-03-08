// static/theme_toggle.js

/**
 * Handles the dark/light mode switching and persistence.
 */
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);

    const toggleBtns = document.querySelectorAll('.theme-toggle');
    toggleBtns.forEach(btn => {
        btn.onclick = () => {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'light' ? 'dark' : 'light';

            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);

            // Optional: Dispatch event for charts to update
            window.dispatchEvent(new CustomEvent('themeChanged', { detail: newTheme }));
        };
    });
}

// Run once DOM is partially loaded
document.addEventListener('DOMContentLoaded', initTheme);
