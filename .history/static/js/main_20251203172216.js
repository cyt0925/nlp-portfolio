// Global Chart Instances
let keywordChart = null;
let trendChart = null;

// 1. Sentiment Analysis
let lastSentimentRecord = null; // Store the last record

async function analyzeSentiment() {
    const text = document.getElementById('sentiment-input').value;
    if (!text) return alert('請輸入文字');

    const btn = document.getElementById('sentiment-btn');
    // Fallback for old button if ID not found (though we just updated HTML)
    if (!btn) return alert('Button not found');
    
    const originalContent = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>分析中...';
    btn.disabled = true;

    try {
        const res = await fetch('/api/simple_sentiment', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({text})
        });
        
        if (!res.ok) {
            const text = await res.text();
            throw new Error(`Server error: ${res.status} ${res.statusText} - ${text}`);
        }
        
        const data = await res.json();
        
        const resultDiv = document.getElementById('sentiment-result');
        const label = document.getElementById('sentiment-label');
        const score = document.getElementById('sentiment-score');
        const iconDiv = document.getElementById('sentiment-icon');
        const historyList = document.getElementById('sentiment-history');
        const explanation = document.getElementById('sentiment-explanation');
        const progressBar = document.getElementById('sentiment-progress');
        
        // Handle History (Save current result as "last record" before updating)
        if (lastSentimentRecord) {
            // Clear "No record" message if it exists
            if (historyList.children[0].innerText === '尚無紀錄') {
                historyList.innerHTML = '';
            }
            
            // Create history item
            const li = document.createElement('li');
            li.className = 'list-group-item bg-transparent d-flex justify-content-between align-items-center border-bottom';
            
            let historyIcon = '';
            if (lastSentimentRecord.raw_label === 'positive') historyIcon = '<i class="fas fa-smile text-success"></i>';
            else if (lastSentimentRecord.raw_label === 'negative') historyIcon = '<i class="fas fa-frown text-danger"></i>';
            else historyIcon = '<i class="fas fa-meh text-secondary"></i>';

            li.innerHTML = `
                <div class="text-truncate" style="max-width: 70%;">
                    ${historyIcon} 
                    <span class="ms-2 text-dark">${lastSentimentRecord.text}</span>
                </div>
                <span class="badge bg-light text-dark border">${lastSentimentRecord.sentiment}</span>
            `;
            
            // Keep only the latest one (as requested "上一筆")
            historyList.innerHTML = ''; 
            historyList.appendChild(li);
        }

        // Update Current Result
        resultDiv.classList.remove('d-none');
        label.innerText = data.sentiment; // Just the text, styling is in HTML
        score.innerText = data.score;
        explanation.innerText = data.explanation;
        
        // Update Progress Bar
        let scoreValue = parseFloat(data.score);
        if (isNaN(scoreValue)) scoreValue = 0;
        const percentage = Math.round(scoreValue * 100);
        
        if(progressBar) {
            progressBar.style.width = `${percentage}%`;
            progressBar.innerText = `${percentage}%`;
            
            // Reset classes
            progressBar.className = 'progress-bar progress-bar-striped progress-bar-animated';
            
            // Color based on label
            if (data.raw_label === 'positive') {
                progressBar.classList.add('bg-success');
                label.className = 'card-title fw-bold mb-1 text-success';
            } else if (data.raw_label === 'negative') {
                progressBar.classList.add('bg-danger');
                label.className = 'card-title fw-bold mb-1 text-danger';
            } else {
                progressBar.classList.add('bg-secondary');
                label.className = 'card-title fw-bold mb-1 text-secondary';
            }
        }

        // Update Icon
        if (data.raw_label === 'positive') {
            iconDiv.innerHTML = '<i class="fas fa-smile text-success"></i>';
        } else if (data.raw_label === 'negative') {
            iconDiv.innerHTML = '<i class="fas fa-frown text-danger"></i>';
        } else {
            iconDiv.innerHTML = '<i class="fas fa-meh text-secondary"></i>';
        }

        // Save current as last record for next time
        lastSentimentRecord = {
            text: text,
            sentiment: data.sentiment,
            score: data.score,
            raw_label: data.raw_label
        };
        
    } catch (e) {
        alert('發生錯誤: ' + e);
    } finally {
        btn.innerHTML = originalContent;
        btn.disabled = false;
    }
}

// 2. Crawler
async function runCrawler() {
    const keyword = document.getElementById('crawler-keyword').value;
    // const source = document.getElementById('crawler-source').value; // Removed Dcard
    const source = 'ptt'; 

    if (!keyword) return alert('請輸入關鍵字');

    const btn = document.querySelector('#crawler button');
    btn.innerText = '爬取中...';
    btn.disabled = true;
    
    const tbody = document.querySelector('#crawler-table tbody');
    tbody.innerHTML = '<tr><td colspan="4" class="text-center">載入中...</td></tr>';

    try {
        const res = await fetch('/api/crawler', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({keyword, source, limit: 10})
        });
        const data = await res.json();
        
        tbody.innerHTML = '';
        if (data.results.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" class="text-center">無資料</td></tr>';
            return;
        }
        
        data.results.forEach(item => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${item.time}</td>
                <td>${item.push || '-'}</td>
                <td>${item.title}</td>
                <td><a href="${item.link}" target="_blank" class="btn btn-sm btn-outline-primary">連結</a></td>
            `;
            tbody.appendChild(tr);
        });
        
    } catch (e) {
        alert('發生錯誤: ' + e);
    } finally {
        btn.innerText = '開始爬取';
        btn.disabled = false;
    }
}

// 3. Keyword Stats
async function analyzeKeywords() {
    const keyword = document.getElementById('keyword-input').value;
    if (!keyword) return alert('請輸入主題');

    const btn = document.querySelector('#keywords button');
    btn.innerText = '分析中...';
    btn.disabled = true;

    try {
        const res = await fetch('/api/keywords', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({keyword})
        });
        const data = await res.json();
        
        const ctx = document.getElementById('keywordChart').getContext('2d');
        
        if (keywordChart) keywordChart.destroy();
        
        keywordChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: '出現次數',
                    data: data.data,
                    backgroundColor: 'rgba(255, 193, 7, 0.6)',
                    borderColor: 'rgba(255, 193, 7, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    title: { display: true, text: `Top 20 關鍵字: ${keyword}` }
                }
            }
        });
        
    } catch (e) {
        alert('發生錯誤: ' + e);
    } finally {
        btn.innerText = '分析 Top 20';
        btn.disabled = false;
    }
}

// 4. Trend Analysis
async function analyzeTrend() {
    const keyword = document.getElementById('trend-input').value;
    if (!keyword) return alert('請輸入主題');

    const btn = document.querySelector('#trend button');
    btn.innerText = '分析中...';
    btn.disabled = true;

    try {
        const res = await fetch('/api/trend', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({keyword})
        });
        const data = await res.json();
        
        const ctx = document.getElementById('trendChart').getContext('2d');
        
        if (trendChart) trendChart.destroy();
        
        trendChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.dates,
                datasets: [
                    {
                        label: '文章篇數',
                        data: data.volumes,
                        type: 'bar',
                        backgroundColor: 'rgba(54, 162, 235, 0.5)',
                        yAxisID: 'y'
                    },
                    {
                        label: '情緒分數 (1-5)',
                        data: data.scores,
                        type: 'line',
                        borderColor: 'rgba(255, 99, 132, 1)',
                        borderWidth: 2,
                        fill: false,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        title: { display: true, text: '篇數' }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        min: 1,
                        max: 5,
                        title: { display: true, text: '情緒分數' },
                        grid: { drawOnChartArea: false }
                    }
                }
            }
        });
        
    } catch (e) {
        alert('發生錯誤: ' + e);
    } finally {
        btn.innerText = '分析趨勢';
        btn.disabled = false;
    }
}

// 5. AI Analyzer
async function analyzeAI() {
    const text = document.getElementById('ai-text').value;
    const apiKey = document.getElementById('ai-key').value;
    
    if (!text) return alert('請輸入留言');
    if (!apiKey) return alert('請輸入 API Key');

    const btn = document.querySelector('#ai button');
    btn.innerText = 'AI 思考中...';
    btn.disabled = true;

    try {
        const res = await fetch('/api/ai_analyze', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({text, api_key: apiKey})
        });
        const data = await res.json();
        
        if (data.error) {
            alert('錯誤: ' + data.error);
            return;
        }
        
        document.getElementById('ai-result').classList.remove('d-none');
        
        const sentimentTitle = document.getElementById('ai-sentiment');
        sentimentTitle.innerHTML = `情緒: ${data.sentiment}`;
        if (data.sentiment.includes('Positive')) sentimentTitle.className = 'card-title text-success';
        else if (data.sentiment.includes('Negative')) sentimentTitle.className = 'card-title text-danger';
        else sentimentTitle.className = 'card-title text-secondary';
        
        document.getElementById('ai-summary').innerText = data.summary;
        
        const tagsDiv = document.getElementById('ai-tags');
        tagsDiv.innerHTML = '';
        data.tags.forEach(tag => {
            const span = document.createElement('span');
            span.className = 'badge bg-secondary me-1';
            span.innerText = tag;
            tagsDiv.appendChild(span);
        });
        
    } catch (e) {
        alert('發生錯誤: ' + e);
    } finally {
        btn.innerText = 'AI 智能分析';
        btn.disabled = false;
    }
}

// Scroll Spy Logic
document.addEventListener('DOMContentLoaded', function() {
    const sections = document.querySelectorAll('section');
    const navLinks = document.querySelectorAll('.nav-link');

    const sectionColors = {
        'home': 'active-home',
        'sentiment': 'active-sentiment',
        'crawler': 'active-crawler',
        'keywords': 'active-keywords',
        'trend': 'active-trend',
        'ai': 'active-ai'
    };

    const observerOptions = {
        root: null,
        rootMargin: '-20% 0px -70% 0px', 
        threshold: 0
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const id = entry.target.getAttribute('id');
                
                // Remove all active classes
                navLinks.forEach(link => {
                    link.classList.remove('active');
                    Object.values(sectionColors).forEach(cls => link.classList.remove(cls));
                });

                // Add active class to current link
                const activeLink = document.querySelector(`.nav-link[href="#${id}"]`);
                if (activeLink) {
                    activeLink.classList.add('active');
                    activeLink.classList.add(sectionColors[id]);
                }
            }
        });
    }, observerOptions);

    sections.forEach(section => {
        observer.observe(section);
    });
});
