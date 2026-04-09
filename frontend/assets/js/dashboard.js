// Dashboard specific JavaScript

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    loadDashboardData();
    setupDashboardCharts();
    startRealTimeUpdates();
});

// Dashboard state
let dashboardData = null;
let charts = {};

// Initialize dashboard
function initializeDashboard() {
    // Check if we're on a dashboard page
    const dashboardType = getDashboardType();
    if (!dashboardType) return;
    
    // Set dashboard title
    document.title = `${capitalizeFirst(dashboardType)} Dashboard - ECD Digital Growth Passport`;
    
    // Load user info
    loadUserInfo();
}

// Get dashboard type from URL
function getDashboardType() {
    const path = window.location.pathname;
    if (path.includes('state.html')) return 'state';
    if (path.includes('district.html')) return 'district';
    if (path.includes('mandal.html')) return 'mandal';
    if (path.includes('supervisor.html')) return 'supervisor';
    if (path.includes('awc.html')) return 'awc';
    if (path.includes('parent.html')) return 'parent';
    return null;
}

// Load user info
function loadUserInfo() {
    const userStr = sessionStorage.getItem('user');
    if (userStr) {
        const user = JSON.parse(userStr);
        const userInfoEl = document.getElementById('userInfo');
        if (userInfoEl) {
            userInfoEl.innerHTML = `
                <i class="fas fa-user-circle"></i>
                <span>${capitalizeFirst(user.role)}: ${user.username}</span>
            `;
        }
    }
}

// Load dashboard data from API
async function loadDashboardData() {
    showLoading();
    
    const dashboardType = getDashboardType();
    const identifier = getIdentifierFromURL();
    
    try {
        let url = `http://localhost:5000/api/dashboard/${dashboardType}`;
        if (identifier) {
            url += `/${identifier}`;
        }
        
        const response = await fetch(url, {
            credentials: 'include'
        });
        
        if (!response.ok) {
            throw new Error('Failed to load dashboard data');
        }
        
        dashboardData = await response.json();
        updateDashboardUI(dashboardData);
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showError('Failed to load dashboard data');
    } finally {
        hideLoading();
    }
}

// Get identifier from URL (district, mandal, awc code)
function getIdentifierFromURL() {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get('id') || urlParams.get('code') || '';
}

// Update dashboard UI with data
function updateDashboardUI(data) {
    updateKPIs(data);
    updateTables(data);
    updateCharts(data);
    updateLists(data);
}

// Update KPI cards
function updateKPIs(data) {
    const kpiElements = {
        'totalChildren': data.total_children,
        'highRiskChildren': data.high_risk_children || data.high_risk_count,
        'interventionSuccess': data.intervention_success,
        'followupCompliance': data.followup_compliance,
        'totalAWCs': data.awc_count || data.awc_centers,
        'exitRate': data.exit_rate
    };
    
    for (const [id, value] of Object.entries(kpiElements)) {
        const element = document.getElementById(id);
        if (element) {
            if (id.includes('Rate') || id.includes('Compliance') || id.includes('Success')) {
                element.textContent = (value || 0) + '%';
            } else {
                element.textContent = formatNumber(value || 0);
            }
        }
    }
}

// Update tables
function updateTables(data) {
    // High risk children table
    const highRiskTable = document.getElementById('highRiskTable');
    if (highRiskTable && data.high_risk_children) {
        let html = '';
        data.high_risk_children.forEach(child => {
            html += `
                <tr onclick="viewChild('${child.child_id}')">
                    <td>${child.child_id}</td>
                    <td>${child.age || ''} months</td>
                    <td>${child.gender || ''}</td>
                    <td>${child.awc_code || child.awc || ''}</td>
                    <td><span class="badge high">${child.num_delays || 0} delays</span></td>
                </tr>
            `;
        });
        highRiskTable.innerHTML = html;
    }
    
    // AWC performance table
    const awcTable = document.getElementById('awcPerformanceTable');
    if (awcTable && data.awc_data) {
        let html = '';
        for (const [awc, stats] of Object.entries(data.awc_data)) {
            html += `
                <tr onclick="viewAWC('${awc}')">
                    <td>${awc}</td>
                    <td>${stats.total || 0}</td>
                    <td>${stats.high_risk || 0}</td>
                    <td>${stats.performance_score || 0}</td>
                </tr>
            `;
        }
        awcTable.innerHTML = html;
    }
}

// Update lists
function updateLists(data) {
    // Priority list
    const priorityList = document.getElementById('priorityList');
    if (priorityList && data.high_risk_children) {
        let html = '';
        data.high_risk_children.slice(0, 5).forEach((child, index) => {
            html += `
                <li>
                    <span class="priority-number">${index + 1}</span>
                    <span class="priority-child">${child.child_id}</span>
                    <span class="badge ${child.risk_category?.toLowerCase() || 'high'}">${child.num_delays || 0} delays</span>
                </li>
            `;
        });
        priorityList.innerHTML = html;
    }
    
    // Recommendations list
    const recommendationsList = document.getElementById('recommendationsList');
    if (recommendationsList && data.recommendations) {
        let html = '';
        data.recommendations.forEach(rec => {
            html += `<li><i class="fas fa-check-circle"></i> ${rec}</li>`;
        });
        recommendationsList.innerHTML = html;
    }
}

// Setup dashboard charts
function setupDashboardCharts() {
    // District risk chart
    const districtCtx = document.getElementById('districtRiskChart');
    if (districtCtx) {
        charts.districtRisk = new Chart(districtCtx, {
            type: 'bar',
            data: {
                labels: [],
                datasets: [{
                    label: 'High Risk Children',
                    data: [],
                    backgroundColor: '#ef4444',
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
    
    // Delay severity chart
    const delayCtx = document.getElementById('delaySeverityChart');
    if (delayCtx) {
        charts.delaySeverity = new Chart(delayCtx, {
            type: 'doughnut',
            data: {
                labels: ['No Delay', '1 Delay', '2 Delays', '3 Delays', '4+ Delays'],
                datasets: [{
                    data: [0, 0, 0, 0, 0],
                    backgroundColor: ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#7f1d1d']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }
    
    // Referral chart
    const referralCtx = document.getElementById('referralChart');
    if (referralCtx) {
        charts.referral = new Chart(referralCtx, {
            type: 'pie',
            data: {
                labels: ['Pending', 'Completed', 'Under Treatment'],
                datasets: [{
                    data: [0, 0, 0],
                    backgroundColor: ['#f59e0b', '#10b981', '#3b82f6']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });
    }
    
    // Improvement trend chart
    const trendCtx = document.getElementById('improvementTrendChart');
    if (trendCtx) {
        charts.trend = new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                    label: 'Improved',
                    data: [0, 0, 0, 0, 0, 0],
                    borderColor: '#10b981',
                    tension: 0.4
                }, {
                    label: 'High Risk',
                    data: [0, 0, 0, 0, 0, 0],
                    borderColor: '#ef4444',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });
    }
}

// Update charts with data
function updateCharts(data) {
    // Update district risk chart
    if (charts.districtRisk && data.district_data) {
        const districts = Object.keys(data.district_data);
        const highRisk = districts.map(d => data.district_data[d].high_risk);
        
        charts.districtRisk.data.labels = districts;
        charts.districtRisk.data.datasets[0].data = highRisk;
        charts.districtRisk.update();
    }
    
    // Update delay severity chart
    if (charts.delaySeverity && data.delay_severity) {
        charts.delaySeverity.data.datasets[0].data = [
            data.delay_severity['0'] || 0,
            data.delay_severity['1'] || 0,
            data.delay_severity['2'] || 0,
            data.delay_severity['3'] || 0,
            (data.delay_severity['4'] || 0) + (data.delay_severity['5+'] || 0)
        ];
        charts.delaySeverity.update();
    }
    
    // Update referral chart
    if (charts.referral && data.referral_status) {
        charts.referral.data.datasets[0].data = [
            data.referral_status.Pending || 0,
            data.referral_status.Completed || 0,
            data.referral_status['Under Treatment'] || 0
        ];
        charts.referral.update();
    }
}

// Start real-time updates
function startRealTimeUpdates() {
    // Update date/time every second
    setInterval(() => {
        const dateTimeEl = document.getElementById('currentDateTime');
        if (dateTimeEl) {
            const now = new Date();
            dateTimeEl.textContent = now.toLocaleString('en-IN', {
                dateStyle: 'medium',
                timeStyle: 'short'
            });
        }
    }, 1000);
    
    // Refresh data every 5 minutes
    setInterval(() => {
        loadDashboardData();
    }, 300000);
}

// View AWC details
function viewAWC(awcCode) {
    window.location.href = `/dashboards/awc.html?code=${awcCode}`;
}

// View child details
function viewChild(childId) {
    window.location.href = `/dashboards/parent.html?id=${childId}`;
}

// Export current view
function exportView() {
    const dashboardType = getDashboardType();
    const identifier = getIdentifierFromURL();
    
    exportToCSV(dashboardData?.high_risk_children || [], 
                `${dashboardType}_${identifier || 'overview'}_${new Date().toISOString().split('T')[0]}.csv`);
}

// Print current view
function printView() {
    window.print();
}

// Show error message
function showError(message) {
    const errorContainer = document.getElementById('errorContainer');
    if (errorContainer) {
        errorContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <span>${message}</span>
                <button onclick="this.parentElement.remove()">×</button>
            </div>
        `;
    }
}

// Helper function to capitalize first letter
function capitalizeFirst(string) {
    return string.charAt(0).toUpperCase() + string.slice(1);
}