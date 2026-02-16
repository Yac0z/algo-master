/* ============================================================
   app.js – Bootstrap: navigation setup + initial data load
   ============================================================ */

document.addEventListener('DOMContentLoaded', function () {
    // Set up tab navigation
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            showTab(this.getAttribute('data-tab'));
        });
    });

    // Load statistics
    loadStats();
});
