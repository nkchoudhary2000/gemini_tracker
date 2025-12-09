// Charts JavaScript using Chart.js

// Chart color schemes
const colors = {
    primary: 'rgb(99, 102, 241)',
    primaryLight: 'rgba(99, 102, 241, 0.2)',
    secondary: 'rgb(139, 92, 246)',
    success: 'rgb(16, 185, 129)',
    successLight: 'rgba(16, 185, 129, 0.2)',
    danger: 'rgb(239, 68, 68)',
    dangerLight: 'rgba(239, 68, 68, 0.2)',
    warning: 'rgb(245, 158, 11)',
    text: 'rgb(241, 245, 249)',
    textMuted: 'rgb(148, 163, 184)',
    grid: 'rgb(51, 65, 85)'
};

// Default chart options
const defaultOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            labels: {
                color: colors.text,
                font: {
                    family: 'Inter'
                }
            }
        }
    },
    scales: {
        x: {
            ticks: {
                color: colors.textMuted,
                font: {
                    family: 'Inter'
                }
            },
            grid: {
                color: colors.grid
            }
        },
        y: {
            ticks: {
                color: colors.textMuted,
                font: {
                    family: 'Inter'
                }
            },
            grid: {
                color: colors.grid
            }
        }
    }
};

let dailyUsageChart, tokenUsageChart, modelUsageChart, errorRateChart;

// Fetch and render charts
async function loadCharts(days = 30) {
    try {
        const response = await fetch(`/api/usage-data/?days=${days}`);
        const data = await response.json();

        renderDailyUsageChart(data.daily_usage);
        renderTokenUsageChart(data.daily_usage);
        renderModelUsageChart(data.model_usage);
        renderErrorRateChart(data.errors);
    } catch (error) {
        console.error('Error loading chart data:', error);
    }
}

// Daily Usage Chart
function renderDailyUsageChart(data) {
    const ctx = document.getElementById('dailyUsageChart');
    if (!ctx) return;

    if (dailyUsageChart) {
        dailyUsageChart.destroy();
    }

    dailyUsageChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.dates,
            datasets: [
                {
                    label: 'Total Requests',
                    data: data.requests,
                    borderColor: colors.primary,
                    backgroundColor: colors.primaryLight,
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Successful',
                    data: data.successful,
                    borderColor: colors.success,
                    backgroundColor: colors.successLight,
                    tension: 0.4,
                    fill: false
                },
                {
                    label: 'Failed',
                    data: data.failed,
                    borderColor: colors.danger,
                    backgroundColor: colors.dangerLight,
                    tension: 0.4,
                    fill: false
                }
            ]
        },
        options: {
            ...defaultOptions,
            plugins: {
                ...defaultOptions.plugins,
                title: {
                    display: false
                }
            }
        }
    });
}

// Token Usage Chart
function renderTokenUsageChart(data) {
    const ctx = document.getElementById('tokenUsageChart');
    if (!ctx) return;

    if (tokenUsageChart) {
        tokenUsageChart.destroy();
    }

    tokenUsageChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.dates,
            datasets: [
                {
                    label: 'Tokens Used',
                    data: data.tokens,
                    backgroundColor: colors.primaryLight,
                    borderColor: colors.primary,
                    borderWidth: 1
                }
            ]
        },
        options: {
            ...defaultOptions,
            plugins: {
                ...defaultOptions.plugins,
                title: {
                    display: false
                }
            }
        }
    });
}

// Model Usage Chart (Pie/Doughnut)
function renderModelUsageChart(data) {
    const ctx = document.getElementById('modelUsageChart');
    if (!ctx) return;

    if (modelUsageChart) {
        modelUsageChart.destroy();
    }

    // Generate colors for each model
    const backgroundColors = [
        'rgba(99, 102, 241, 0.8)',
        'rgba(139, 92, 246, 0.8)',
        'rgba(16, 185, 129, 0.8)',
        'rgba(245, 158, 11, 0.8)',
        'rgba(239, 68, 68, 0.8)',
        'rgba(59, 130, 246, 0.8)',
        'rgba(236, 72, 153, 0.8)',
        'rgba(14, 165, 233, 0.8)',
        'rgba(34, 197, 94, 0.8)',
        'rgba(168, 85, 247, 0.8)'
    ];

    modelUsageChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.data,
                    backgroundColor: backgroundColors.slice(0, data.labels.length),
                    borderWidth: 2,
                    borderColor: 'rgb(15, 23, 42)'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: colors.text,
                        font: {
                            family: 'Inter'
                        },
                        padding: 15
                    }
                }
            }
        }
    });
}

// Error Rate Chart
function renderErrorRateChart(data) {
    const ctx = document.getElementById('errorRateChart');
    if (!ctx) return;

    if (errorRateChart) {
        errorRateChart.destroy();
    }

    errorRateChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.dates,
            datasets: [
                {
                    label: 'Errors',
                    data: data.counts,
                    backgroundColor: colors.dangerLight,
                    borderColor: colors.danger,
                    borderWidth: 1
                }
            ]
        },
        options: {
            ...defaultOptions,
            plugins: {
                ...defaultOptions.plugins,
                title: {
                    display: false
                }
            }
        }
    });
}

// Date range selector
document.addEventListener('DOMContentLoaded', function () {
    const dateRangeSelector = document.getElementById('dateRange');
    if (dateRangeSelector) {
        // Load initial charts
        loadCharts(30);

        // Update charts when date range changes
        dateRangeSelector.addEventListener('change', function () {
            const days = parseInt(this.value);
            loadCharts(days);
        });

        // Auto-refresh every 60 seconds
        setInterval(() => {
            const days = parseInt(dateRangeSelector.value);
            loadCharts(days);
        }, 60000);
    }
});
