/* ============================================================
   validation.js – Validation / word identification tab
   ============================================================ */

/**
 * Identify the root(s) and scheme(s) for a given Arabic word.
 */
async function identifyWord() {
    const word = document.getElementById('validate-word').value;
    const result = await apiCall('/api/identify-word', 'POST', { word });

    const resultDiv = document.getElementById('validation-result');
    if (result.found) {
        const resultsHtml = result.results.map(r => `
            <div class="derivation-item">
                جذر: ${escapeHtml(r.root)}<br>وزن: ${escapeHtml(r.scheme)}
            </div>
        `).join('');
        resultDiv.innerHTML = `
            <div class="result success">
                <div class="result-title">✓ نتائج التحليل:</div>
                <div class="derivations-list">${resultsHtml}</div>
            </div>
        `;
    } else {
        resultDiv.innerHTML = `<div class="result error"><div class="result-content">${escapeHtml(result.message)}</div></div>`;
    }
}
