/* ============================================================
   utils.js – Shared utility functions
   ============================================================ */

/**
 * Escape HTML special characters to prevent XSS.
 * @param {string} str - The string to escape
 * @returns {string}
 */
function escapeHtml(str) {
    if (str == null) return '';
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(String(str)));
    return div.innerHTML;
}

/**
 * Generic API call helper.
 * @param {string}  endpoint  - URL path
 * @param {string}  method    - HTTP method (default GET)
 * @param {Object}  data      - JSON body (optional)
 * @returns {Promise<Object>}
 */
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: { 'Content-Type': 'application/json' }
        };
        if (data) options.body = JSON.stringify(data);
        const response = await fetch(endpoint, options);
        return await response.json();
    } catch (error) {
        console.error('Error:', error);
        return { error: true, message: 'خطأ في الاتصال' };
    }
}

/**
 * Show a specific tab and update the active nav button.
 * @param {string} tabName - The id of the tab to show
 */
function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.getElementById(tabName).classList.add('active');

    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    const activeBtn = document.querySelector(`.nav-btn[data-tab="${tabName}"]`);
    if (activeBtn) activeBtn.classList.add('active');
}

/**
 * Load system statistics into the header cards.
 */
async function loadStats() {
    const data = await apiCall('/api/stats');
    if (data.error) return;
    document.getElementById('stat-roots').textContent = data.roots_count || 0;
    document.getElementById('stat-schemes').textContent = data.schemes_count || 0;
    document.getElementById('stat-derivations').textContent = data.possible_derivations || 0;
}

/**
 * Display a flash message inside a target element.
 * @param {string} selector  - CSS selector of the message div
 * @param {boolean} success  - true for success, false for error
 * @param {string} text      - message text
 */
function showMessage(selector, success, text) {
    const el = document.querySelector(selector);
    if (!el) return;
    el.className = `message ${success ? 'success' : 'error'} show`;
    el.textContent = text;
    // Auto-hide after 5 seconds
    setTimeout(() => { el.classList.remove('show'); }, 5000);
}
