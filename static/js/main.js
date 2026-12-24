// Hospital Management System - Main JS

document.addEventListener('DOMContentLoaded', function() {
    const sidebar = document.getElementById('sidebar');
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebarToggleMobile = document.getElementById('sidebarToggleMobile');
    const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
    const toggleIcon = sidebarToggle ? sidebarToggle.querySelector('i') : null;
    const toggleBtnIcon = sidebarToggleBtn ? sidebarToggleBtn.querySelector('i') : null;

    // Toggle sidebar collapsed state (desktop)
    function toggleSidebar() {
        if (!sidebar) return;
        const isCollapsed = sidebar.classList.toggle('collapsed');
        // Update toggle icon
        if (toggleIcon) {
            toggleIcon.className = isCollapsed ? 'bi bi-chevron-right fs-5' : 'bi bi-chevron-left fs-5';
        }
        if (toggleBtnIcon) {
            toggleBtnIcon.className = isCollapsed ? 'bi bi-chevron-right' : 'bi bi-chevron-left';
        }
    }

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', toggleSidebar);
    }

    if (sidebarToggleBtn && sidebar) {
        sidebarToggleBtn.addEventListener('click', toggleSidebar);
    }

    // Mobile sidebar toggle (off-canvas)
    if (sidebarToggleMobile && sidebar) {
        sidebarToggleMobile.addEventListener('click', function() {
            sidebar.classList.toggle('show');
        });
    }

    // Close mobile sidebar when clicking outside
    document.addEventListener('click', function(e) {
        if (sidebar && sidebar.classList.contains('show') &&
            !sidebar.contains(e.target) &&
            !sidebarToggleMobile.contains(e.target)) {
            sidebar.classList.remove('show');
        }
    });

    // Auto-dismiss alerts after 5 seconds
    document.querySelectorAll('.alert-dismissible').forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 5000);
    });

    // Confirm delete actions
    document.querySelectorAll('[data-confirm]').forEach(function(el) {
        el.addEventListener('click', function(e) {
            if (!confirm(this.dataset.confirm)) {
                e.preventDefault();
            }
        });
    });

    // Active nav link highlighting
    const currentPath = window.location.pathname;
    document.querySelectorAll('.sidebar .nav-link').forEach(function(link) {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
});
