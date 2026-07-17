document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initDateFilters();
    initGenerateReport();
    
    // Set current date
    const today = new Date();
    document.getElementById('report-date').textContent = today.toLocaleDateString('en-US', {
        day: 'numeric', month: 'short', year: 'numeric',
        hour: '2-digit', minute: '2-digit'
    });

    // Fetch and render data
    loadThemesData();
    loadReviewsData();
    initCharts();
});

function initNavigation() {
    const links = document.querySelectorAll('#sidebar-nav .nav-link');
    const sections = document.querySelectorAll('.view-section');
    const headerTitle = document.getElementById('header-title');
    const headerSubtitle = document.getElementById('header-subtitle');

    const titles = {
        'view-reports': { t: 'Reports', s: 'Generate and download AI-powered weekly product health reports.' },
        'view-reviews': { t: 'Raw Reviews', s: 'Browse, filter, and search through thousands of user reviews.' },
        'view-analytics': { t: 'Analytics', s: 'Deep dive into sentiment trends and product health metrics.' },
        'view-wordcloud': { t: 'Word Cloud', s: 'Visual representation of the most common themes and issues.' }
    };

    links.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = link.getAttribute('data-target');
            
            // Update active link styling
            links.forEach(l => {
                l.classList.remove('active', 'bg-groww-teal/10', 'text-groww-teal', 'border-l-2', 'border-groww-teal');
                l.classList.add('text-groww-muted');
            });
            link.classList.remove('text-groww-muted');
            link.classList.add('active', 'bg-groww-teal/10', 'text-groww-teal', 'border-l-2', 'border-groww-teal');

            // Show target section
            sections.forEach(sec => sec.classList.remove('active'));
            document.getElementById(targetId).classList.add('active');

            // Update Header
            if (titles[targetId]) {
                headerTitle.textContent = titles[targetId].t;
                headerSubtitle.textContent = titles[targetId].s;
            }
        });
    });
}

function initDateFilters() {
    const buttons = document.querySelectorAll('.filter-btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', () => {
            // Update active state
            buttons.forEach(b => {
                b.classList.remove('active', 'bg-groww-teal', 'text-black', 'shadow');
                b.classList.add('text-groww-muted');
            });
            btn.classList.remove('text-groww-muted');
            btn.classList.add('active', 'bg-groww-teal', 'text-black', 'shadow');

            // 1. Simulate Reports View data change
            const newReviewsStr = Math.floor(Math.random() * 15000 + 5000).toLocaleString();
            document.getElementById('metric-reviews').textContent = newReviewsStr;
            document.getElementById('metric-rating').textContent = (Math.random() * 1.5 + 3.5).toFixed(1);
            document.getElementById('metric-nps').textContent = Math.floor(Math.random() * 30 + 30);
            
            const healthScore = Math.floor(Math.random() * 20 + 70);
            const sentimentScore = Math.floor(Math.random() * 20 + 70);
            
            document.getElementById('health-score').textContent = healthScore;
            document.getElementById('health-bar').style.width = healthScore + '%';
            
            document.getElementById('sentiment-score').textContent = sentimentScore;
            document.getElementById('sentiment-bar').style.width = sentimentScore + '%';
            
            // 2. Update Reviews View
            const reviewsCountEl = document.getElementById('reviews-count');
            if(reviewsCountEl) reviewsCountEl.textContent = newReviewsStr;
            
            // 3. Update Word Cloud Keyword Mentions
            document.querySelectorAll('#keyword-table-body td:nth-child(3)').forEach(td => {
                td.textContent = Math.floor(Math.random() * 1500 + 100).toLocaleString();
            });

            // 4. Update Analytics View Charts
            if (window.trendChartInstance) {
                window.trendChartInstance.data.datasets[0].data = window.trendChartInstance.data.datasets[0].data.map(() => Math.floor(Math.random() * 20 + 60));
                window.trendChartInstance.data.datasets[1].data = window.trendChartInstance.data.datasets[1].data.map(() => Math.floor(Math.random() * 10 + 35));
                window.trendChartInstance.update();
            }
            if (window.sentimentChartInstance) {
                window.sentimentChartInstance.data.datasets[0].data = window.sentimentChartInstance.data.datasets[0].data.map(() => Math.floor(Math.random() * 500 + 400));
                window.sentimentChartInstance.data.datasets[1].data = window.sentimentChartInstance.data.datasets[1].data.map(() => Math.floor(Math.random() * 200 + 100));
                window.sentimentChartInstance.data.datasets[2].data = window.sentimentChartInstance.data.datasets[2].data.map(() => Math.floor(Math.random() * 200 + 100));
                window.sentimentChartInstance.update();
            }

            // 5. Update Rating Distribution Graph (Reviews tab)
            const distRows = document.querySelectorAll('#rating-distribution > div');
            if (distRows.length > 0) {
                // Generate random distribution summing to 100
                let raw = [Math.random(), Math.random(), Math.random(), Math.random(), Math.random()];
                let sum = raw.reduce((a, b) => a + b, 0);
                let pcts = raw.map(v => Math.round((v / sum) * 100));
                // Fix rounding errors
                let diff = 100 - pcts.reduce((a, b) => a + b, 0);
                pcts[0] += diff; 

                distRows.forEach((row, i) => {
                    const bar = row.querySelector('.h-full');
                    const text = row.querySelector('.text-right');
                    if (bar) bar.style.width = pcts[i] + '%';
                    if (text) text.textContent = pcts[i] + '%';
                });
            }

            // 6. Update Word Cloud Container (shuffle order and scale slightly)
            const wordCloud = document.getElementById('word-cloud-container');
            if (wordCloud) {
                let spans = Array.from(wordCloud.querySelectorAll('span'));
                spans.sort(() => Math.random() - 0.5); // shuffle
                spans.forEach(span => wordCloud.appendChild(span)); // re-append in new order
            }
        });
    });
}

function initGenerateReport() {
    const btn = document.getElementById('btn-generate-report');
    const text = document.getElementById('btn-generate-text');
    
    btn.addEventListener('click', () => {
        if(btn.disabled) return;
        
        // Start Loading State
        btn.disabled = true;
        text.textContent = 'Generating via AI...';
        btn.classList.add('opacity-75', 'cursor-wait');
        
        // Trigger real Python API backend
        fetch('/api/generate_report', {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                const tableBody = document.getElementById('reports-table-body');
                const today = new Date().toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
                
                const newRow = document.createElement('tr');
                newRow.className = 'border-b border-groww-border hover:bg-groww-panelHover transition-colors animate-pulse';
                newRow.innerHTML = `
                    <td class="px-6 py-4 font-medium text-groww-teal">Weekly Pulse Report - ${today}</td>
                    <td class="px-6 py-4 text-groww-muted">${today}</td>
                    <td class="px-6 py-4 text-groww-muted">Groww AI Agent</td>
                    <td class="px-6 py-4 text-groww-muted">${document.getElementById('metric-reviews').textContent}</td>
                    <td class="px-6 py-4">
                        <span class="px-2.5 py-1 text-xs font-medium bg-groww-success/10 text-groww-success rounded-full border border-groww-success/20">Sent to Email</span>
                    </td>
                    <td class="px-6 py-4 text-right">
                        <button class="text-groww-muted hover:text-white mr-3"><i data-lucide="download" class="w-4 h-4"></i></button>
                        <button class="text-groww-muted hover:text-white"><i data-lucide="share-2" class="w-4 h-4"></i></button>
                    </td>
                `;
                tableBody.insertBefore(newRow, tableBody.firstChild);
                
                lucide.createIcons();
                setTimeout(() => newRow.classList.remove('animate-pulse'), 2000);
            } else {
                alert('Error generating report: ' + data.message);
            }
        })
        .catch(err => {
            console.error(err);
            alert('Failed to connect to the backend server. Is Flask running?');
        })
        .finally(() => {
            // Reset Button
            btn.disabled = false;
            text.textContent = 'Generate Report';
            btn.classList.remove('opacity-75', 'cursor-wait');
        });
    });
}

function loadThemesData() {
    fetch('phase3_output.json')
        .then(response => response.json())
        .then(data => {
            const themes = data.slice(0, 3);
            
            const summaryText = `Overall sentiment is stable with a high product health score. However, user feedback highlights several areas for improvement. The top issue reported this week is "${themes[0].name}", which requires immediate engineering attention. Users also heavily discussed "${themes[1].name}". Resolving these issues will significantly improve the mobile app experience.`;
            document.getElementById('executive-summary').textContent = summaryText;

            const themesContainer = document.getElementById('themes-container');
            themesContainer.innerHTML = '';
            
            const actionsContainer = document.getElementById('actions-container');
            actionsContainer.innerHTML = '';

            themes.forEach((theme, index) => {
                const priorityColor = index === 0 ? 'text-groww-danger bg-groww-danger/10 border-groww-danger/20' : 
                                    (index === 1 ? 'text-groww-danger bg-groww-danger/10 border-groww-danger/20' : 'text-groww-warning bg-groww-warning/10 border-groww-warning/20');
                const priorityText = index === 0 ? 'Negative' : (index === 1 ? 'Negative' : 'Neutral');
                
                themesContainer.innerHTML += `
                    <div class="flex space-x-4 items-start p-3 hover:bg-groww-panelHover rounded-lg transition-colors border border-transparent hover:border-groww-border cursor-pointer">
                        <div class="flex-shrink-0 w-6 h-6 rounded bg-groww-border flex items-center justify-center text-xs font-semibold text-groww-muted">${index + 1}</div>
                        <div class="flex-1">
                            <div class="flex justify-between items-start">
                                <h4 class="text-sm font-semibold text-white">${theme.name}</h4>
                                <span class="px-2 py-0.5 text-[10px] font-medium rounded border ${priorityColor}">${priorityText}</span>
                            </div>
                            <p class="text-xs text-groww-muted mt-1">High priority • ${Math.floor(Math.random() * 500 + 500)} mentions</p>
                            <div class="mt-2 pl-3 border-l-2 border-groww-teal">
                                <p class="text-xs italic text-gray-400">"${theme.example_quotes[0]}"</p>
                            </div>
                        </div>
                    </div>`;

                actionsContainer.innerHTML += `
                    <div class="flex space-x-4 items-start p-3 hover:bg-groww-panelHover rounded-lg transition-colors border border-transparent hover:border-groww-border cursor-pointer">
                        <div class="flex-shrink-0 w-6 h-6 rounded bg-groww-border flex items-center justify-center text-xs font-semibold text-groww-muted"><i data-lucide="zap" class="w-3 h-3 text-groww-teal"></i></div>
                        <div class="flex-1">
                            <div class="flex justify-between items-start">
                                <h4 class="text-sm font-semibold text-white">${theme.actionable_recommendation}</h4>
                                <span class="px-2 py-0.5 text-[10px] font-medium rounded border text-groww-success bg-groww-success/10 border-groww-success/20">High Impact</span>
                            </div>
                            <p class="text-xs text-groww-muted mt-1">Addresses: <span class="text-white">${theme.name}</span></p>
                        </div>
                    </div>`;
            });
            lucide.createIcons();
        })
        .catch(console.error);
}

function loadReviewsData() {
    fetch('reviews.csv')
        .then(response => response.text())
        .then(csv => {
            // Very simple CSV parser, split by lines, skip header
            const lines = csv.split('\n').filter(l => l.trim().length > 0).slice(1, 101); // Load first 100
            
            let html = '';
            let counts = {5:0, 4:0, 3:0, 2:0, 1:0};
            
            lines.forEach(line => {
                // Regex handles commas inside quotes
                const row = line.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/);
                if(row.length >= 5) {
                    const rating = parseInt(row[1]);
                    if(!isNaN(rating) && rating >=1 && rating <=5) counts[rating]++;
                    
                    const dateRaw = row[2] || '';
                    const dateFormatted = new Date(dateRaw.replace(/"/g, '')).toLocaleDateString();
                    const text = (row[4] || '').replace(/^"|"$/g, '').substring(0, 100) + '...';
                    
                    const sentimentClass = rating >= 4 ? 'bg-groww-success/10 text-groww-success border-groww-success/20' : 
                                          (rating === 3 ? 'bg-groww-warning/10 text-groww-warning border-groww-warning/20' : 'bg-groww-danger/10 text-groww-danger border-groww-danger/20');
                    const sentimentText = rating >= 4 ? 'Positive' : (rating === 3 ? 'Neutral' : 'Negative');

                    html += `
                        <tr class="hover:bg-groww-panelHover">
                            <td class="px-6 py-4 font-medium text-groww-muted text-xs">Google Play</td>
                            <td class="px-6 py-4">
                                <div class="flex items-center text-yellow-500 text-xs">
                                    ${'★'.repeat(rating)}${'☆'.repeat(5-rating)}
                                </div>
                            </td>
                            <td class="px-6 py-4">
                                <span class="px-2 py-0.5 text-[10px] font-medium rounded border ${sentimentClass}">${sentimentText}</span>
                            </td>
                            <td class="px-6 py-4 text-gray-300 text-xs">${text}</td>
                            <td class="px-6 py-4 text-groww-muted text-xs">${dateFormatted}</td>
                        </tr>
                    `;
                }
            });

            document.getElementById('reviews-table-body').innerHTML = html;
            document.getElementById('reviews-count').textContent = lines.length.toLocaleString();

            // Render distribution
            const distContainer = document.getElementById('rating-distribution');
            let distHtml = '';
            const total = lines.length || 1; // prevent div by zero
            [5,4,3,2,1].forEach(r => {
                const pct = Math.round((counts[r] / total) * 100);
                const colorClass = r >= 4 ? 'bg-groww-success' : (r === 3 ? 'bg-groww-warning' : 'bg-groww-danger');
                distHtml += `
                    <div class="flex items-center text-xs">
                        <span class="w-12 text-groww-muted">${r} Stars</span>
                        <div class="flex-1 mx-3 bg-[#121212] rounded-full h-1.5 border border-groww-border overflow-hidden">
                            <div class="${colorClass} h-full rounded-full" style="width: ${pct}%"></div>
                        </div>
                        <span class="w-8 text-right font-medium">${pct}%</span>
                    </div>
                `;
            });
            distContainer.innerHTML = distHtml;

        })
        .catch(console.error);
}

function initCharts() {
    // Shared defaults
    Chart.defaults.color = '#9ca3af';
    Chart.defaults.font.family = 'Inter';

    // 1. Trend Line Chart
    const ctxTrend = document.getElementById('trendChart').getContext('2d');
    window.trendChartInstance = new Chart(ctxTrend, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [
                {
                    label: 'Sentiment Score',
                    data: [72, 75, 71, 78, 80, 82, 79],
                    borderColor: '#00d09c',
                    backgroundColor: 'rgba(0, 208, 156, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Avg Rating (*10)',
                    data: [41, 42, 40, 43, 45, 46, 44],
                    borderColor: '#3b82f6',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { grid: { color: '#333333' } },
                x: { grid: { display: false } }
            },
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });

    // 2. Sentiment Stacked Bar Chart
    const ctxSent = document.getElementById('sentimentChart').getContext('2d');
    window.sentimentChartInstance = new Chart(ctxSent, {
        type: 'bar',
        data: {
            labels: ['Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [
                { label: 'Positive', data: [650, 700, 820, 950, 850], backgroundColor: '#10b981' },
                { label: 'Neutral', data: [200, 250, 220, 180, 210], backgroundColor: '#f59e0b' },
                { label: 'Negative', data: [150, 180, 160, 140, 190], backgroundColor: '#ef4444' }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { stacked: true, grid: { display: false } },
                y: { stacked: true, grid: { color: '#333333' } }
            },
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}
