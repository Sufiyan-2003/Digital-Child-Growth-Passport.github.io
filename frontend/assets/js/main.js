// Main JavaScript for ECD Dashboard

// Global state
let currentUser = null;
let theme = localStorage.getItem('theme') || 'light';

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    checkAuth();
    initializeTooltips();
    setupEventListeners();
    loadInitialData();
});

// Check authentication
function checkAuth() {
    const userStr = sessionStorage.getItem('user');
    if (userStr) {
        currentUser = JSON.parse(userStr);
        updateUIForUser();
    }
}

// Update UI based on user role
function updateUIForUser() {
    if (!currentUser) return;
    
    // Show/hide elements based on role
    const roleElements = document.querySelectorAll('[data-role]');
    roleElements.forEach(el => {
        const allowedRoles = el.dataset.role.split(',');
        if (allowedRoles.includes(currentUser.role)) {
            el.style.display = 'block';
        } else {
            el.style.display = 'none';
        }
    });
}

// Initialize tooltips
function initializeTooltips() {
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(el => {
        el.addEventListener('mouseenter', showTooltip);
        el.addEventListener('mouseleave', hideTooltip);
    });
}

function showTooltip(e) {
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = e.target.dataset.tooltip;
    document.body.appendChild(tooltip);
    
    const rect = e.target.getBoundingClientRect();
    tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
    tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
    
    e.target._tooltip = tooltip;
}

function hideTooltip(e) {
    if (e.target._tooltip) {
        e.target._tooltip.remove();
        delete e.target._tooltip;
    }
}

// Setup event listeners
function setupEventListeners() {
    // Logout button
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', logout);
    }
    
    // Refresh button
    const refreshBtn = document.getElementById('refreshBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', refreshData);
    }
    
    // Search input
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', debounce(handleSearch, 500));
    }
}

// Load initial data
function loadInitialData() {
    showLoading();
    
    // Load based on current page
    const page = window.location.pathname.split('/').pop();
    
    setTimeout(() => {
        hideLoading();
    }, 1000);
}

// Show loading skeleton
function showLoading() {
    const skeleton = document.getElementById('loadingSkeleton');
    if (skeleton) {
        skeleton.style.display = 'flex';
    }
}

// Hide loading skeleton
function hideLoading() {
    const skeleton = document.getElementById('loadingSkeleton');
    if (skeleton) {
        skeleton.style.display = 'none';
    }
}

// Logout function
async function logout() {
    try {
        await fetch('http://localhost:5000/api/auth/logout', {
            method: 'POST',
            credentials: 'include'
        });
    } catch (error) {
        console.error('Logout error:', error);
    } finally {
        sessionStorage.clear();
        window.location.href = '/login.html';
    }
}

// Refresh data
async function refreshData() {
    showLoading();
    // Reload current page data
    location.reload();
}

// Handle search
async function handleSearch(e) {
    const query = e.target.value;
    if (query.length < 3) return;
    
    try {
        const response = await fetch(`http://localhost:5000/api/dashboard/search?q=${query}`, {
            credentials: 'include'
        });
        const results = await response.json();
        displaySearchResults(results);
    } catch (error) {
        console.error('Search error:', error);
    }
}

// Display search results
function displaySearchResults(results) {
    const container = document.getElementById('searchResults');
    if (!container) return;
    
    if (results.length === 0) {
        container.innerHTML = '<p class="no-results">No results found</p>';
        return;
    }
    
    let html = '<ul class="search-results-list">';
    results.forEach(child => {
        html += `
            <li onclick="viewChild('${child.child_id}')">
                <span class="child-id">${child.child_id}</span>
                <span class="child-details">${child.age} months, ${child.gender}</span>
                <span class="badge ${child.risk_category.toLowerCase()}">${child.risk_category}</span>
            </li>
        `;
    });
    html += '</ul>';
    
    container.innerHTML = html;
}

// View child details
function viewChild(childId) {
    window.location.href = `/dashboards/parent.html?id=${childId}`;
}

// Debounce function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Format number with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Format percentage
function formatPercentage(num) {
    return num.toFixed(1) + '%';
}

// Get color based on risk level
function getRiskColor(risk) {
    switch(risk.toLowerCase()) {
        case 'low': return '#10b981';
        case 'medium': return '#f59e0b';
        case 'high': return '#ef4444';
        case 'critical': return '#7f1d1d';
        default: return '#6b7280';
    }
}

// Export data as CSV
function exportToCSV(data, filename) {
    const csv = convertToCSV(data);
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}

// Convert JSON to CSV
function convertToCSV(objArray) {
    const array = typeof objArray !== 'object' ? JSON.parse(objArray) : objArray;
    let str = '';
    
    for (let i = 0; i < array.length; i++) {
        let line = '';
        for (let index in array[i]) {
            if (line !== '') line += ',';
            line += array[i][index];
        }
        str += line + '\r\n';
    }
    return str;
}