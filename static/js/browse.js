/* ============================================================
   browse.js – Browse tab (list all roots / schemes)
   ============================================================ */

/**
 * Display all roots with their validated derived words and frequencies.
 */
async function showAllRoots() {
    const result = await apiCall('/api/roots');

    let html = '<h3>جميع الجذور</h3><div class="table-container"><table>' +
        '<tr><th>الجذر</th><th>عدد المشتقات</th><th>المشتقات (التكرار)</th></tr>';

    result.forEach(root => {
        let derivsHtml = '—';
        if (root.derived_details && root.derived_details.length > 0) {
            derivsHtml = root.derived_details
                .map(d => `${escapeHtml(d.word)} <span class="freq-badge">×${d.frequency}</span>`)
                .join(' ، ');
        }
        html += `<tr>
            <td>${escapeHtml(root.word)}</td>
            <td>${root.derivations_count}</td>
            <td>${derivsHtml}</td>
        </tr>`;
    });

    html += '</table></div>';
    document.getElementById('browse-result').innerHTML = html;
}

/**
 * Display all schemes (without the description column).
 */
async function showAllSchemes() {
    const result = await apiCall('/api/schemes');

    let html = '<h3>جميع الأوزان</h3><div class="table-container"><table>' +
        '<tr><th>الوزن</th><th>الفئة</th></tr>';

    result.forEach(scheme => {
        html += `<tr><td>${escapeHtml(scheme.name)}</td><td>${escapeHtml(scheme.category)}</td></tr>`;
    });

    html += '</table></div>';
    document.getElementById('browse-result').innerHTML = html;
}
