// Chart utility functions

// Create radar chart for child development
function createRadarChart(canvasId, domainScores) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    return new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Gross Motor', 'Fine Motor', 'Language', 'Cognitive', 'Social-Emotional'],
            datasets: [{
                label: 'Developmental Quotient',
                data: [
                    domainScores.GM || 0,
                    domainScores.FM || 0,
                    domainScores.LC || 0,
                    domainScores.COG || 0,
                    domainScores.SE || 0
                ],
                backgroundColor: 'rgba(102, 126, 234, 0.2)',
                borderColor: '#667eea',
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: '#667eea'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 130,
                    ticks: {
                        stepSize: 20
                    }
                }
            }
        }
    });
}

// Create timeline chart
function createTimelineChart(canvasId, timelineData) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: timelineData.map(d => d.date),
            datasets: [{
                label: 'Risk Score',
                data: timelineData.map(d => d.score),
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Risk Score: ${context.raw}`;
                        }
                    }
                }
            }
        }
    });
}

// Create comparison chart
function createComparisonChart(canvasId, baselineData, followupData) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    return new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Gross Motor', 'Fine Motor', 'Language', 'Cognitive', 'Social-Emotional'],
            datasets: [{
                label: 'Baseline',
                data: baselineData,
                backgroundColor: 'rgba(239, 68, 68, 0.2)',
                borderColor: '#ef4444',
                pointBackgroundColor: '#ef4444'
            }, {
                label: 'Follow-up',
                data: followupData,
                backgroundColor: 'rgba(16, 185, 129, 0.2)',
                borderColor: '#10b981',
                pointBackgroundColor: '#10b981'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 130
                }
            }
        }
    });
}

// Create heatmap
function createHeatmap(containerId, districtData) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    let html = '<div class="heatmap-grid">';
    
    Object.entries(districtData).forEach(([district, data]) => {
        const riskPercentage = (data.high_risk / data.total * 100).toFixed(1);
        let riskClass = 'low';
        if (riskPercentage > 30) riskClass = 'critical';
        else if (riskPercentage > 20) riskClass = 'high';
        else if (riskPercentage > 10) riskClass = 'medium';
        
        html += `
            <div class="heatmap-item ${riskClass}">
                <span class="district">${district}</span>
                <span class="percentage">${riskPercentage}%</span>
                <span class="count">(${data.high_risk}/${data.total})</span>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

// Create stacked bar chart for delays
function createStackedBarChart(canvasId, delayData) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(delayData),
            datasets: [{
                label: 'Number of Children',
                data: Object.values(delayData),
                backgroundColor: [
                    '#10b981',
                    '#3b82f6',
                    '#f59e0b',
                    '#ef4444',
                    '#7f1d1d'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of Children'
                    }
                }
            }
        }
    });
}

// Create gauge chart for risk score
function createGaugeChart(canvasId, score) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    let color;
    if (score < 25) color = '#10b981';
    else if (score < 50) color = '#3b82f6';
    else if (score < 75) color = '#f59e0b';
    else color = '#ef4444';
    
    return new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [score, 100 - score],
                backgroundColor: [color, '#e5e7eb'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '70%',
            plugins: {
                tooltip: { enabled: false },
                legend: { display: false }
            }
        }
    });
}