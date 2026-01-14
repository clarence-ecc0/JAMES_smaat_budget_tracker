// Chart.js Configuration
Chart.defaults.color = '#e0e0e0';
Chart.defaults.borderColor = 'rgba(147, 51, 234, 0.3)';

// Category Pie Chart
function renderCategoryPieChart(labels, values) {
    const ctx = document.getElementById('categoryPieChart');
    if (!ctx) return;
    
    const colors = [
        '#9333ea', '#a855f7', '#c084fc', '#e879f9', '#f0abfc', '#fae8ff'
    ];
    
    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: colors,
                borderColor: '#1a0a1f',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#e0e0e0',
                        font: {
                            size: 12,
                            family: 'Poppins'
                        },
                        padding: 15
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(30, 10, 50, 0.9)',
                    titleColor: '#c084fc',
                    bodyColor: '#e0e0e0',
                    borderColor: '#9333ea',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            let label = context.label || '';
                            let value = context.parsed || 0;
                            let total = context.dataset.data.reduce((a, b) => a + b, 0);
                            let percentage = ((value / total) * 100).toFixed(1);
                            return ` ${label}: ₦${value.toFixed(2)} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Category Bar Chart
function renderCategoryBarChart(labels, values) {
    const ctx = document.getElementById('categoryBarChart');
    if (!ctx) return;
    
    const colors = ['#c084fc', '#a855f7', '#9333ea', '#7c3aed', '#6b21a8'];
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Amount (₦)',
                data: values,
                backgroundColor: colors,
                borderColor: colors,
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(30, 10, 50, 0.9)',
                    titleColor: '#c084fc',
                    bodyColor: '#e0e0e0',
                    borderColor: '#9333ea',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return ` ₦${context.parsed.x.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: '#e0e0e0',
                        callback: function(value) {
                            return '₦' + value.toLocaleString();
                        }
                    },
                    grid: {
                        color: 'rgba(147, 51, 234, 0.2)'
                    }
                },
                y: {
                    ticks: {
                        color: '#e0e0e0'
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Spending Trends Line Chart
function renderSpendingTrendsChart(dates, amounts) {
    const ctx = document.getElementById('spendingTrendsChart');
    if (!ctx) return;
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'Daily Spending',
                data: amounts,
                borderColor: '#c084fc',
                backgroundColor: 'rgba(147, 51, 234, 0.3)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#e879f9',
                pointBorderColor: '#c084fc',
                pointBorderWidth: 2,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(30, 10, 50, 0.9)',
                    titleColor: '#c084fc',
                    bodyColor: '#e0e0e0',
                    borderColor: '#9333ea',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return ` ₦${context.parsed.y.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: '#e0e0e0',
                        maxRotation: 45,
                        minRotation: 45
                    },
                    grid: {
                        color: 'rgba(147, 51, 234, 0.2)'
                    }
                },
                y: {
                    ticks: {
                        color: '#e0e0e0',
                        callback: function(value) {
                            return '₦' + value.toLocaleString();
                        }
                    },
                    grid: {
                        color: 'rgba(147, 51, 234, 0.2)'
                    }
                }
            }
        }
    });
}

// Monthly Spending Bar Chart
function renderMonthlyChart(months, amounts) {
    const ctx = document.getElementById('monthlyChart');
    if (!ctx) return;
    
    const colors = ['#6b21a8', '#7c3aed', '#9333ea', '#a855f7', '#c084fc', '#e879f9'];
    const backgroundColors = amounts.map((_, index) => colors[index % colors.length]);
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: months,
            datasets: [{
                label: 'Monthly Spending',
                data: amounts,
                backgroundColor: backgroundColors,
                borderColor: backgroundColors,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(30, 10, 50, 0.9)',
                    titleColor: '#c084fc',
                    bodyColor: '#e0e0e0',
                    borderColor: '#9333ea',
                    borderWidth: 1,
                    callbacks: {
                        label: function(context) {
                            return ` ₦${context.parsed.y.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: '#e0e0e0'
                    },
                    grid: {
                        display: false
                    }
                },
                y: {
                    ticks: {
                        color: '#e0e0e0',
                        callback: function(value) {
                            return '₦' + value.toLocaleString();
                        }
                    },
                    grid: {
                        color: 'rgba(147, 51, 234, 0.2)'
                    }
                }
            }
        }
    });
}
