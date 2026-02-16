/* ============================================================
   manage.js – Administration tab (add / delete roots, schemes,
               and derived words)
   ============================================================ */

/* ---- Add ---- */

async function addRoot() {
    const root = document.getElementById('add-root').value;
    const result = await apiCall('/api/add-root', 'POST', { root });

    if (result.success) {
        showMessage('#add-root-msg', true, result.message);
        document.getElementById('add-root').value = '';
        loadStats();
    } else {
        showMessage('#add-root-msg', false, result.message);
    }
}

async function addScheme() {
    const name = document.getElementById('add-scheme-name').value;
    const description = document.getElementById('add-scheme-desc').value;
    const category = document.getElementById('add-scheme-cat').value;
    const result = await apiCall('/api/add-scheme', 'POST', { name, description, category });

    if (result.success) {
        showMessage('#add-scheme-msg', true, result.message);
        document.getElementById('add-scheme-name').value = '';
        document.getElementById('add-scheme-desc').value = '';
        loadStats();
    } else {
        showMessage('#add-scheme-msg', false, result.message);
    }
}

/* ---- Delete root ---- */

async function deleteRoot() {
    const root = document.getElementById('del-root').value.trim();
    if (!root) { showMessage('#del-root-msg', false, 'أدخل الجذر'); return; }
    if (!confirm(`هل أنت متأكد من حذف الجذر "${root}"؟`)) return;
    const result = await apiCall('/api/delete-root', 'POST', { root });

    if (result.success) {
        showMessage('#del-root-msg', true, result.message);
        document.getElementById('del-root').value = '';
        loadStats();
    } else {
        showMessage('#del-root-msg', false, result.message);
    }
}

/* ---- Delete scheme ---- */

async function deleteScheme() {
    const name = document.getElementById('del-scheme').value.trim();
    if (!name) { showMessage('#del-scheme-msg', false, 'أدخل اسم الوزن'); return; }
    if (!confirm(`هل أنت متأكد من حذف الوزن "${name}"؟`)) return;
    const result = await apiCall('/api/delete-scheme', 'POST', { name });

    if (result.success) {
        showMessage('#del-scheme-msg', true, result.message);
        document.getElementById('del-scheme').value = '';
        loadStats();
    } else {
        showMessage('#del-scheme-msg', false, result.message);
    }
}

/* ---- Delete derived word ---- */

async function deleteDerived() {
    const root = document.getElementById('del-derived-root').value.trim();
    const derived = document.getElementById('del-derived-word').value.trim();
    if (!root || !derived) {
        showMessage('#del-derived-msg', false, 'أدخل الجذر والمشتق');
        return;
    }
    if (!confirm(`هل أنت متأكد من حذف المشتق "${derived}"؟`)) return;
    const result = await apiCall('/api/delete-derived', 'POST', { root, derived });

    if (result.success) {
        showMessage('#del-derived-msg', true, result.message);
        document.getElementById('del-derived-word').value = '';
    } else {
        showMessage('#del-derived-msg', false, result.message);
    }
}
