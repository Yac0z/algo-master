/* ============================================================
   generation.js – Derivation / word generation tab
   ============================================================ */

/**
 * Generate a derived word from a root + scheme pair.
 */
async function generateWord() {
    const root = document.getElementById('gen-root').value;
    const scheme = document.getElementById('gen-scheme').value;
    const result = await apiCall('/api/generate-word', 'POST', { root, scheme });

    const resultDiv = document.getElementById('generation-result');
    if (result.success) {
        resultDiv.innerHTML = `
            <div class="result success">
                <div class="result-title">✓ الكلمة المشتقة:</div>
                <div style="font-size:1.5em;color:var(--primary);font-weight:bold;margin-top:10px;">
                    ${escapeHtml(result.result)}
                </div>
            </div>
        `;
    } else {
        resultDiv.innerHTML = `<div class="result error"><div class="result-content">${escapeHtml(result.message)}</div></div>`;
    }
}
