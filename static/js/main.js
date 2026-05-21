/**
 * Campus Lost & Found — Main JavaScript
 * Handles sidebar toggle, image previews, toast auto-dismiss, and other UI interactions.
 */

document.addEventListener('DOMContentLoaded', function () {

    // =========================================================
    // Sidebar Toggle (Mobile)
    // =========================================================
    const sidebar = document.getElementById('sidebar');
    const menuToggle = document.getElementById('menu-toggle');
    const sidebarClose = document.getElementById('sidebar-close');

    if (menuToggle && sidebar) {
        menuToggle.addEventListener('click', function () {
            sidebar.classList.add('open');
        });
    }
    if (sidebarClose && sidebar) {
        sidebarClose.addEventListener('click', function () {
            sidebar.classList.remove('open');
        });
    }
    // Close sidebar on outside click (mobile)
    document.addEventListener('click', function (e) {
        if (sidebar && sidebar.classList.contains('open')) {
            if (!sidebar.contains(e.target) && e.target !== menuToggle && !menuToggle.contains(e.target)) {
                sidebar.classList.remove('open');
            }
        }
    });

    // =========================================================
    // Toast Auto-Dismiss
    // =========================================================
    const toasts = document.querySelectorAll('.toast');
    toasts.forEach(function (toast, index) {
        setTimeout(function () {
            toast.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(30px)';
            setTimeout(function () {
                toast.remove();
            }, 400);
        }, 4000 + (index * 500));
    });

    // =========================================================
    // File Upload Preview
    // =========================================================
    const fileInputs = document.querySelectorAll('.file-upload-area input[type="file"]');
    fileInputs.forEach(function (input) {
        const area = input.closest('.file-upload-area');
        const content = area.querySelector('.file-upload-content');
        const preview = area.querySelector('.file-preview');
        const previewImg = area.querySelector('.file-preview img');
        const removeBtn = area.querySelector('.file-remove');

        if (!preview || !previewImg) return;

        input.addEventListener('change', function () {
            const file = this.files[0];
            if (file && file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = function (e) {
                    previewImg.src = e.target.result;
                    if (content) content.style.display = 'none';
                    preview.style.display = 'inline-block';
                };
                reader.readAsDataURL(file);
            }
        });

        if (removeBtn) {
            removeBtn.addEventListener('click', function (e) {
                e.preventDefault();
                e.stopPropagation();
                input.value = '';
                previewImg.src = '';
                preview.style.display = 'none';
                if (content) content.style.display = 'block';
            });
        }

        // Drag & drop visual feedback
        area.addEventListener('dragover', function (e) {
            e.preventDefault();
            area.style.borderColor = 'var(--primary)';
            area.style.background = 'var(--primary-light)';
        });
        area.addEventListener('dragleave', function () {
            area.style.borderColor = '';
            area.style.background = '';
        });
        area.addEventListener('drop', function () {
            area.style.borderColor = '';
            area.style.background = '';
        });
    });

    // =========================================================
    // Confirmation Tooltips for Dangerous Actions
    // =========================================================
    // Already handled via inline onclick confirm() in templates

    // =========================================================
    // Auto-submit filters on change
    // =========================================================
    const autoSubmitSelects = document.querySelectorAll('.filter-select[onchange]');
    // These are handled inline, but ensure they work

    // =========================================================
    // Smooth scroll for anchor links
    // =========================================================
    document.querySelectorAll('a[href^="#"]').forEach(function (link) {
        link.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // =========================================================
    // Animate stat cards on view
    // =========================================================
    const statNumbers = document.querySelectorAll('.stat-number');
    if (statNumbers.length > 0 && 'IntersectionObserver' in window) {
        const observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    const el = entry.target;
                    const finalValue = parseInt(el.textContent) || 0;
                    if (finalValue <= 0) return;

                    let current = 0;
                    const step = Math.max(1, Math.floor(finalValue / 30));
                    const interval = setInterval(function () {
                        current += step;
                        if (current >= finalValue) {
                            current = finalValue;
                            clearInterval(interval);
                        }
                        el.textContent = current;
                    }, 30);

                    observer.unobserve(el);
                }
            });
        }, { threshold: 0.5 });

        statNumbers.forEach(function (el) {
            observer.observe(el);
        });
    }

    // =========================================================
    // Active page highlight (already via Django template blocks)
    // Fallback: match URL
    // =========================================================
    const navLinks = document.querySelectorAll('.sidebar-nav .nav-link');
    const currentPath = window.location.pathname;
    navLinks.forEach(function (link) {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

});
