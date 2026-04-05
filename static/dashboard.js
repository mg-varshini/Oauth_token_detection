// Dashboard JavaScript - Enhanced Interactive Features

let updateInterval;
let isUpdating = false;

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    startAutoUpdate();
});

// Initialize dashboard components
function initializeDashboard() {
    updateDashboard();
    setupEventListeners();
    animateMetrics();
}

// Set up event listeners
function setupEventListeners() {
    // Refresh button
    const refreshBtn = document.querySelector('.action-button.tertiary');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', function(e) {
            e.preventDefault();
            updateDashboard();
            showRefreshAnimation();
        });
    }

    // Auto-update toggle (could be added to UI later)
    window.addEventListener('beforeunload', stopAutoUpdate);
}

// Start automatic updates
function startAutoUpdate() {
    updateInterval = setInterval(updateDashboard, 10000); // Update every 10 seconds
}

// Stop automatic updates
function stopAutoUpdate() {
    if (updateInterval) {
        clearInterval(updateInterval);
    }
}

// Update all dashboard data
async function updateDashboard() {
    if (isUpdating) return;
    isUpdating = true;

    try {
        await Promise.all([
            updateStatistics(),
            updateRecentAlerts(),
            updateRecentActivity(),
            updateLastRefreshTime()
        ]);
    } catch (error) {
        console.error('Error updating dashboard:', error);
    } finally {
        isUpdating = false;
    }
}

// Update statistics with animations
async function updateStatistics() {
    try {
        const response = await fetch('/api/statistics');
        const data = await response.json();

        animateValue('total-requests', data.total_requests);
        animateValue('total-alerts', data.suspicious_alerts);
        animateValue('active-users', data.active_tokens);

        // Update trend indicators
        updateTrends(data);
    } catch (error) {
        console.error('Error updating statistics:', error);
    }
}

// Animate numeric values
function animateValue(elementId, newValue) {
    const element = document.getElementById(elementId);
    if (!element) return;

    const currentValue = parseInt(element.textContent) || 0;
    const difference = newValue - currentValue;

    if (difference === 0) return;

    const duration = 1000; // 1 second
    const steps = 60;
    const stepValue = difference / steps;
    let currentStep = 0;

    const timer = setInterval(() => {
        currentStep++;
        const current = Math.round(currentValue + (stepValue * currentStep));
        element.textContent = current;

        if (currentStep >= steps) {
            clearInterval(timer);
            element.textContent = newValue;
        }
    }, duration / steps);
}

// Update trend indicators
function updateTrends(data) {
    // This would require historical data to calculate trends
    // For now, just update the status colors
    const alertsElement = document.querySelector('.total-alerts .metric-trend');
    if (alertsElement) {
        if (data.suspicious_alerts > 5) {
            alertsElement.textContent = '🚨 Critical';
            alertsElement.className = 'metric-trend danger';
        } else if (data.suspicious_alerts > 0) {
            alertsElement.textContent = '⚠️ Warning';
            alertsElement.className = 'metric-trend warning';
        } else {
            alertsElement.textContent = '✅ Normal';
            alertsElement.className = 'metric-trend positive';
        }
    }
}

// Update recent alerts
async function updateRecentAlerts() {
    try {
        const response = await fetch('/api/alerts');
        const data = await response.json();
        const alerts = data.alerts || data;

        const alertsList = document.querySelector('.alerts-list');
        if (!alertsList) return;

        if (alerts.length === 0) {
            alertsList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">✅</div>
                    <h3>No Recent Alerts</h3>
                    <p>All systems operating normally</p>
                </div>
            `;
            return;
        }

        const recentAlerts = alerts.slice(-5).reverse();
        alertsList.innerHTML = recentAlerts.map(alert => {
            const severity = getAlertSeverity(alert);
            const icon = getAlertIcon(alert.alert_type || alert.type);

            return `
                <div class="alert-item ${severity.class}">
                    <div class="alert-icon">${icon}</div>
                    <div class="alert-content">
                        <div class="alert-title">${alert.alert_type || alert.type}</div>
                        <div class="alert-details">${alert.details || alert.description || 'Suspicious activity detected'}</div>
                        <div class="alert-meta">
                            <span class="alert-user">${alert.user}</span>
                            <span class="alert-time">${formatTimestamp(alert.timestamp)}</span>
                        </div>
                    </div>
                    <div class="alert-severity">
                        <span class="severity-badge ${severity.class}">${severity.level}</span>
                    </div>
                </div>
            `;
        }).join('');
    } catch (error) {
        console.error('Error updating alerts:', error);
    }
}

// Update recent activity
async function updateRecentActivity() {
    try {
        const response = await fetch('/api/activity');
        const activity = await response.json();

        const activityList = document.querySelector('.activity-list');
        if (!activityList) return;

        if (activity.length === 0) {
            activityList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">📊</div>
                    <h3>No Recent Activity</h3>
                    <p>Token usage will appear here</p>
                </div>
            `;
            return;
        }

        const recentActivity = activity.slice(-10).reverse();
        activityList.innerHTML = recentActivity.map(entry => {
            const icon = getMethodIcon(entry.method);
            const methodClass = `activity-method ${entry.method.toLowerCase()}`;

            return `
                <div class="activity-item">
                    <div class="activity-icon">${icon}</div>
                    <div class="activity-content">
                        <div class="activity-endpoint">${entry.endpoint}</div>
                        <div class="activity-details">
                            <span class="activity-user">${entry.user}</span>
                            <span class="activity-ip">${entry.ip}</span>
                            <span class="${methodClass}">${entry.method}</span>
                        </div>
                        <div class="activity-time">${formatTimestamp(entry.timestamp)}</div>
                    </div>
                </div>
            `;
        }).join('');
    } catch (error) {
        console.error('Error updating activity:', error);
    }
}

// Update last refresh time
function updateLastRefreshTime() {
    const now = new Date();
    const timeString = now.toLocaleTimeString();
    const timeElement = document.getElementById('last-update');
    if (timeElement) {
        timeElement.textContent = timeString;
    }
}

// Show refresh animation
function showRefreshAnimation() {
    const refreshBtn = document.querySelector('.action-button.tertiary');
    if (refreshBtn) {
        refreshBtn.style.transform = 'scale(0.95)';
        setTimeout(() => {
            refreshBtn.style.transform = 'scale(1)';
        }, 150);
    }
}

// Animate metrics on load
function animateMetrics() {
    const metricCards = document.querySelectorAll('.metric-card');
    metricCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';

        setTimeout(() => {
            card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

// Helper functions
function getAlertSeverity(alert) {
    const type = alert.alert_type || alert.type || '';
    if (type.includes('Scope Violation') || type.includes('Multiple IP')) {
        return { class: 'high-severity', level: 'High' };
    }
    return { class: 'medium-severity', level: 'Medium' };
}

function getAlertIcon(type) {
    if (type.includes('Scope')) return '🚫';
    if (type.includes('Multiple IP')) return '🌐';
    if (type.includes('High Frequency')) return '⚡';
    if (type.includes('Unauthorized')) return '🔒';
    return '⚠️';
}

function getMethodIcon(method) {
    switch (method.toUpperCase()) {
        case 'GET': return '👁️';
        case 'POST': return '➕';
        case 'PUT': return '✏️';
        case 'DELETE': return '🗑️';
        default: return '🔄';
    }
}

function formatTimestamp(timestamp) {
    if (!timestamp) return 'Unknown';

    try {
        const date = new Date(timestamp);
        const now = new Date();
        const diffMs = now - date;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);

        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        if (diffDays < 7) return `${diffDays}d ago`;

        return date.toLocaleDateString();
    } catch (error) {
        return timestamp;
    }
}

// Export functions for potential use in other scripts
window.Dashboard = {
    update: updateDashboard,
    startAutoUpdate: startAutoUpdate,
    stopAutoUpdate: stopAutoUpdate
};
