/* ============================================================
   search.js – Search tab (root search + scheme search)
   ============================================================ */

/**
 * Search for a root and display results including
 * validated derived words with their frequencies.
 */
async function searchRoot() {
    const root = document.getElementById('search-root').value;
    const result = await apiCall('/api/search-root', 'POST', { root });

    const resultDiv = document.getElementById('search-root-result');
    if (result.found) {
        let derivsHtml = '';
        if (result.derived_details && result.derived_details.length > 0) {
            derivsHtml = '<div class="derivations-list">' +
                result.derived_details.map(d =>
                    `<div class="derivation-item">${escapeHtml(d.word)}<span class="freq-badge">×${d.frequency}</span></div>`
                ).join('') +
                '</div>';
        } else {
            derivsHtml = '<p style="margin-top:10px;color:#7f8c8d;">لا توجد مشتقات محفوظة بعد</p>';
        }
        resultDiv.innerHTML = `
            <div class="result success">
                <div class="result-title">✓ الجذر: ${escapeHtml(result.root)}</div>
                <div class="result-content">
                    عدد المشتقات المحفوظة: ${result.derivations_count}
                    ${derivsHtml}
                </div>
            </div>
        `;
    } else {
        resultDiv.innerHTML = `<div class="result error"><div class="result-content">${escapeHtml(result.message)}</div></div>`;
    }
}

/**
 * Search for a scheme and display its details.
 */
async function searchScheme() {
    const scheme = document.getElementById('search-scheme').value;
    const result = await apiCall('/api/search-scheme', 'POST', { scheme });

    const resultDiv = document.getElementById('search-scheme-result');
    if (result.found) {
        resultDiv.innerHTML = `
            <div class="result success">
                <div class="result-title">✓ الوزن: ${escapeHtml(result.name)}</div>
                <div class="result-content">
                    الفئة: ${escapeHtml(result.category)}
                </div>
            </div>
        `;
    } else {
        resultDiv.innerHTML = `<div class="result error"><div class="result-content">${escapeHtml(result.message)}</div></div>`;
    }
}
