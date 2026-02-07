document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('sqlInput');
    const lineNumbers = document.getElementById('lineNumbers');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const clearBtn = document.getElementById('clearBtn');
    const resultsContainer = document.getElementById('results');

    // Line numbers logic
    input.addEventListener('input', () => {
        const lines = input.value.split('\n').length;
        lineNumbers.innerHTML = Array(lines).fill(0).map((_, i) => i + 1).join('<br>');
    });

    // Clear Logic
    clearBtn.addEventListener('click', () => {
        input.value = '';
        lineNumbers.innerHTML = '1';
        resultsContainer.classList.add('hidden');
        input.focus();
    });

    // Analyze Logic
    analyzeBtn.addEventListener('click', async () => {
        const query = input.value.trim();
        if (!query) return;

        analyzeBtn.disabled = true;
        analyzeBtn.textContent = 'Analyzing...';

        try {
            const response = await fetch('/api/parse', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query })
            });

            const data = await response.json();
            renderResults(data);
        } catch (error) {
            console.error('Error:', error);
            resultsContainer.innerHTML = `<div class="error-item">Failed to connect to server.</div>`;
            resultsContainer.classList.remove('hidden');
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = 'Analyze Query';
        }
    });

    function renderResults(data) {
        resultsContainer.classList.remove('hidden');
        resultsContainer.innerHTML = '';

        if (data.success) {
            resultsContainer.innerHTML = `
                <div class="result-header success">
                    <span>✅ Valid SQL Query</span>
                </div>
                <p>No syntax errors found.</p>
            `;
        } else {
            let html = `
                <div class="result-header error">
                    <span>❌ Syntax Errors Found</span>
                </div>
            `;

            data.errors.forEach(err => {
                html += `
                    <div class="error-item">
                        <span class="label">Error</span>
                        ${escapeHtml(err)}
                    </div>
                `;
            });

            if (data.suggestions && data.suggestions.length > 0) {
                html += `<h3>Suggestions</h3>`;
                data.suggestions.forEach(sug => {
                    html += `
                        <div class="suggestion-item">
                            <span class="label">Tip</span>
                            ${escapeHtml(sug)}
                        </div>
                    `;
                });
            }

            resultsContainer.innerHTML = html;
        }
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});
