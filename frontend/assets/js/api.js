// API service for ECD Dashboard

const API_BASE_URL = 'http://localhost:5000/api';

// Generic API request function
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    
    const defaultOptions = {
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    const fetchOptions = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(url, fetchOptions);
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'API request failed');
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// Auth API
export const authAPI = {
    login: (username, password) => 
        apiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ username, password })
        }),
    
    logout: () => 
        apiRequest('/auth/logout', { method: 'POST' }),
    
    getCurrentUser: () => 
        apiRequest('/auth/me'),
    
    registerParent: (data) => 
        apiRequest('/auth/register/parent', {
            method: 'POST',
            body: JSON.stringify(data)
        }),
    
    validateAWC: (awcCode) => 
        apiRequest(`/auth/validate/awc/${awcCode}`),
    
    validateChild: (childId) => 
        apiRequest(`/auth/validate/child/${childId}`)
};

// Dashboard API
export const dashboardAPI = {
    getState: () => 
        apiRequest('/dashboard/state'),
    
    getDistrict: (district) => 
        apiRequest(`/dashboard/district/${district}`),
    
    getMandal: (mandal) => 
        apiRequest(`/dashboard/mandal/${mandal}`),
    
    getAWC: (awcCode) => 
        apiRequest(`/dashboard/awc/${awcCode}`),
    
    getChild: (childId) => 
        apiRequest(`/dashboard/child/${childId}`),
    
    search: (query, filters = {}) => {
        const params = new URLSearchParams({ q: query, ...filters });
        return apiRequest(`/dashboard/search?${params}`);
    },
    
    exportData: (level, identifier) => 
        apiRequest(`/dashboard/export/${level}/${identifier}`)
};

// AI API
export const aiAPI = {
    predictChild: (childId) => 
        apiRequest(`/ai/predict/${childId}`),
    
    batchPredictAWC: (awcCode) => 
        apiRequest(`/ai/batch-predict/${awcCode}`),
    
    getPriorityList: (level, identifier) => 
        apiRequest(`/ai/priority-list/${level}/${identifier}`),
    
    explainPrediction: (childId) => 
        apiRequest(`/ai/explain/${childId}`),
    
    getRiskTrends: (level, identifier) => 
        apiRequest(`/ai/trends/${level}/${identifier}`),
    
    retrainModel: () => 
        apiRequest('/ai/retrain', { method: 'POST' })
};

// Export all APIs
export default {
    auth: authAPI,
    dashboard: dashboardAPI,
    ai: aiAPI
};