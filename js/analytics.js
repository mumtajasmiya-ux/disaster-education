// Chart.js Statistics Visualiser Engine

class AnalyticsDashboard {
    constructor() {
        this.progressData = typeof studentProgressData !== 'undefined' ? studentProgressData : { earthquake: 0, flood: 0, fire: 0, cyclone: 0, tsunami: 0 };
        this.quizHistory = typeof rawQuizResults !== 'undefined' ? rawQuizResults : [];
        this.simData = typeof simulationScoresData !== 'undefined' ? simulationScoresData : { value: 0 };
        
        this.isDark = document.body.classList.contains('dark-mode');
        this.charts = {};

        this.init();
    }

    init() {
        this.renderLineChart();
        this.renderPieChart();
        this.renderCompareBarChart();
        this.setupThemeWatcher();
    }

    getThemeColors() {
        return {
            textColor: this.isDark ? '#cbd5e1' : '#475569',
            gridColor: this.isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.05)',
            primaryColor: '#2563eb',
            accentColor: '#8b5cf6',
            successColor: '#10b981',
            warningColor: '#f59e0b',
            dangerColor: '#ef4444'
        };
    }

    setupThemeWatcher() {
        const themeBtn = document.getElementById('themeToggleBtn');
        if (themeBtn) {
            themeBtn.addEventListener('click', () => {
                // Wait slightly for dashboard.js to toggle class
                setTimeout(() => {
                    this.isDark = document.body.classList.contains('dark-mode');
                    this.rebuildCharts();
                }, 100);
            });
        }
    }

    rebuildCharts() {
        // Destroy existing instances to prevent overlays
        Object.keys(this.charts).forEach(key => {
            if (this.charts[key]) this.charts[key].destroy();
        });
        this.renderLineChart();
        this.renderPieChart();
        this.renderCompareBarChart();
    }

    // Line Chart: disaster stages completed
    renderLineChart() {
        const ctx = document.getElementById('progressLineChart');
        if (!ctx) return;
        const colors = this.getThemeColors();

        this.charts.line = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Earthquake', 'Flood', 'Fire Accident', 'Cyclone', 'Tsunami'],
                datasets: [{
                    label: 'Training Milestones Achieved (Max 4)',
                    data: [
                        this.progressData.earthquake,
                        this.progressData.flood,
                        this.progressData.fire,
                        this.progressData.cyclone,
                        this.progressData.tsunami
                    ],
                    borderColor: colors.primaryColor,
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.3,
                    pointBackgroundColor: colors.primaryColor,
                    pointRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { labels: { color: colors.textColor, font: { family: 'Outfit' } } }
                },
                scales: {
                    x: {
                        grid: { color: colors.gridColor },
                        ticks: { color: colors.textColor, font: { family: 'Outfit' } }
                    },
                    y: {
                        min: 0,
                        max: 4,
                        ticks: { stepSize: 1, color: colors.textColor, font: { family: 'Outfit' } },
                        grid: { color: colors.gridColor }
                    }
                }
            }
        });
    }

    // Pie Chart: Preparedness segments count
    renderPieChart() {
        const ctx = document.getElementById('preparednessPieChart');
        if (!ctx) return;
        const colors = this.getThemeColors();

        const sum = Object.values(this.progressData).reduce((a,b) => a+b, 0);

        this.charts.pie = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Earthquake', 'Flood', 'Fire', 'Cyclone', 'Tsunami'],
                datasets: [{
                    data: [
                        this.progressData.earthquake || 0.1,
                        this.progressData.flood || 0.1,
                        this.progressData.fire || 0.1,
                        this.progressData.cyclone || 0.1,
                        this.progressData.tsunami || 0.1
                    ],
                    backgroundColor: [
                        colors.warningColor,
                        colors.primaryColor,
                        colors.dangerColor,
                        '#00cec9',
                        colors.successColor
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { color: colors.textColor, font: { family: 'Outfit' } }
                    }
                }
            }
        });
    }

    // Bar Chart: Quiz Scores vs Simulation values
    renderCompareBarChart() {
        const ctx = document.getElementById('compareBarChart');
        if (!ctx) return;
        const colors = this.getThemeColors();

        // Calculate latest quiz scores for each disaster
        const quizScores = { earthquake: 0, flood: 0, fire: 0, cyclone: 0, tsunami: 0 };
        this.quizHistory.forEach(q => {
            const type = q.disaster_type.toLowerCase();
            // Store highest or latest percentage score
            const scorePct = Math.round((q.score / q.total_questions) * 100);
            if (scorePct > quizScores[type]) {
                quizScores[type] = scorePct;
            }
        });

        // Map simulation ratings: completed simulator is worth 100 points
        const simRatings = {
            earthquake: this.progressData.earthquake >= 3 ? 100 : 0,
            flood: this.progressData.flood >= 3 ? 100 : 0,
            fire: this.progressData.fire >= 3 ? 100 : 0,
            cyclone: this.progressData.cyclone >= 3 ? 100 : 0,
            tsunami: this.progressData.tsunami >= 3 ? 100 : 0
        };

        this.charts.bar = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Earthquake', 'Flood', 'Fire Accident', 'Cyclone', 'Tsunami'],
                datasets: [
                    {
                        label: 'Quiz High Score (%)',
                        data: [
                            quizScores.earthquake,
                            quizScores.flood,
                            quizScores.fire,
                            quizScores.cyclone,
                            quizScores.tsunami
                        ],
                        backgroundColor: colors.primaryColor,
                        borderRadius: 6
                    },
                    {
                        label: 'Simulation Readiness Rating',
                        data: [
                            simRatings.earthquake,
                            simRatings.flood,
                            simRatings.fire,
                            simRatings.cyclone,
                            simRatings.tsunami
                        ],
                        backgroundColor: colors.accentColor,
                        borderRadius: 6
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { labels: { color: colors.textColor, font: { family: 'Outfit' } } }
                },
                scales: {
                    x: {
                        grid: { color: 'transparent' },
                        ticks: { color: colors.textColor, font: { family: 'Outfit' } }
                    },
                    y: {
                        min: 0,
                        max: 100,
                        ticks: { color: colors.textColor, font: { family: 'Outfit' } },
                        grid: { color: colors.gridColor }
                    }
                }
            }
        });
    }
}

// Instantiate
document.addEventListener('DOMContentLoaded', () => {
    window.analyticsDashboard = new AnalyticsDashboard();
});
