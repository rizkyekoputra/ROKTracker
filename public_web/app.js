// Format numbers to be more readable
function formatNumber(num) {
    return num.toLocaleString('en-US');
}

// Chart instances
let trendsChart = null;
let predictionChart = null;
let kvkChart = null;
let comparisonChart = null;

// Pagination state
let currentPage = 0;
let totalGovernors = 0;
let governorsData = [];

// Initialize all data on page load
document.addEventListener('DOMContentLoaded', () => {
    fetchKingdomSummary();
    fetchKingdomTrends();
    fetchGovernorRankings();
    fetchKvKStats();
    fetchAllianceRankings();
    fetchActivityScores();
    
    // Set up event listeners
    document.getElementById('rankingMetric').addEventListener('change', fetchGovernorRankings);
    document.getElementById('activityDays').addEventListener('change', fetchActivityScores);
    
    // Add pagination event listeners
    document.getElementById('pageSize').addEventListener('change', () => {
        currentPage = 0;
        fetchGovernorRankings();
    });
    document.getElementById('prevPage').addEventListener('click', () => {
        if (currentPage > 0) {
            currentPage--;
            updateGovernorsTable();
        }
    });
    document.getElementById('nextPage').addEventListener('click', () => {
        const pageSize = parseInt(document.getElementById('pageSize').value);
        if ((currentPage + 1) * pageSize < totalGovernors) {
            currentPage++;
            updateGovernorsTable();
        }
    });
});

// Fetch and display kingdom summary
async function fetchKingdomSummary() {
    try {
        const response = await fetch('/api/kingdom/summary');
        const data = await response.json();
        
        document.getElementById('activeGovernors').textContent = formatNumber(data.active_governors);
        document.getElementById('avgPower').textContent = data.avg_power;
        document.getElementById('powerChange').textContent = data.power_change;
        document.getElementById('avgKillpoints').textContent = data.avg_killpoints;
        document.getElementById('kpChange').textContent = data.kp_change;
        document.getElementById('t4t5Kills').textContent = data.total_t4t5;
        
        const now = new Date();
        document.getElementById('lastUpdate').textContent = `Last updated: ${now.toLocaleString()}`;
    } catch (error) {
        console.error('Error fetching kingdom summary:', error);
    }
}

// Fetch and display kingdom trends
async function fetchKingdomTrends() {
    try {
        const response = await fetch('/api/kingdom/trends');
        const data = await response.json();
        
        const ctx = document.getElementById('trendsChart').getContext('2d');
        
        if (trendsChart) {
            trendsChart.destroy();
        }
        
        trendsChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.dates,
                datasets: [
                    {
                        label: 'Average Power',
                        data: data.avgPower.map(v => v / 1_000_000),
                        borderColor: '#3498db',
                        tension: 0.4
                    },
                    {
                        label: 'Average Kill Points',
                        data: data.avgKillpoints.map(v => v / 1_000_000),
                        borderColor: '#e74c3c',
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: value => `${value}M`
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error fetching kingdom trends:', error);
    }
}

// Fetch and display governor rankings
async function fetchGovernorRankings() {
    try {
        const metric = document.getElementById('rankingMetric').value;
        const response = await fetch(`/api/governors/top/${metric}`);
        governorsData = await response.json();
        totalGovernors = governorsData.length;
        updateGovernorsTable();
    } catch (error) {
        console.error('Error fetching governor rankings:', error);
    }
}

// Update the governors table with current page data
function updateGovernorsTable() {
    const pageSize = parseInt(document.getElementById('pageSize').value);
    const startIndex = currentPage * pageSize;
    const endIndex = Math.min(startIndex + pageSize, totalGovernors);
    
    const tbody = document.querySelector('#governorsTable tbody');
    tbody.innerHTML = '';
    
    const pageData = governorsData.slice(startIndex, endIndex);
    
    pageData.forEach((gov, index) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${startIndex + index + 1}</td>
            <td>${gov.name}</td>
            <td>${gov.governor_id}</td>
            <td>${formatNumber(gov.power)}</td>
            <td>${formatNumber(gov.killpoints)}</td>
            <td>${formatNumber(gov.t4t5_kills || 0)}</td>
            <td>${formatNumber(gov.deads || 0)}</td>
            <td>${formatNumber(gov.helps || 0)}</td>
            <td>${gov.alliance || '-'}</td>
            <td>${formatNumber(gov.growth_30d || 0)}</td>
            <td>
                <button onclick="showPrediction('${gov.governor_id}')" class="btn btn-sm btn-primary">Predict</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
    
    // Update pagination controls
    document.getElementById('pageInfo').textContent = 
        `Showing ${startIndex + 1}-${endIndex} of ${totalGovernors} governors`;
    document.getElementById('prevPage').disabled = currentPage === 0;
    document.getElementById('nextPage').disabled = endIndex >= totalGovernors;
}

// Fetch and display KvK statistics
async function fetchKvKStats() {
    try {
        const response = await fetch('/api/kvk/current');
        const data = await response.json();
        
        // Update KvK chart
        const ctx = document.getElementById('kvkChart').getContext('2d');
        
        if (kvkChart) {
            kvkChart.destroy();
        }
        
        kvkChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.kingdoms,
                datasets: [
                    {
                        label: 'Power',
                        data: data.power,
                        backgroundColor: '#3498db'
                    },
                    {
                        label: 'Kills',
                        data: data.kills,
                        backgroundColor: '#e74c3c'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });
        
        // Update pass status table
        const tbody = document.querySelector('#passTable tbody');
        tbody.innerHTML = '';
        
        data.passes.forEach(pass => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>Pass ${pass.id}</td>
                <td>${pass.status}</td>
                <td>${pass.control}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error('Error fetching KvK stats:', error);
    }
}

// Compare governors
async function compareGovernors() {
    const gov1Value = document.getElementById('governor1').value;
    const gov2Value = document.getElementById('governor2').value;
    const gov1Type = document.getElementById('governor1Type').value;
    const gov2Type = document.getElementById('governor2Type').value;
    
    if (!gov1Value || !gov2Value) return;
    
    try {
        const response = await fetch(`/api/governors/compare`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                governor1: gov1Value,
                governor2: gov2Value,
                type1: gov1Type,
                type2: gov2Type
            })
        });
        const data = await response.json();
        
        const ctx = document.getElementById('comparisonChart').getContext('2d');
        
        if (comparisonChart) {
            comparisonChart.destroy();
        }
        
        comparisonChart = new Chart(ctx, {
            type: 'radar',
            data: {
                labels: ['Power', 'Kill Points', 'T4/T5 Kills', 'Activity', 'Growth Rate', 'Deads', 'Helps'],
                datasets: [
                    {
                        label: data.governor1.name,
                        data: data.governor1.stats,
                        borderColor: '#3498db',
                        backgroundColor: 'rgba(52, 152, 219, 0.2)',
                        fill: true
                    },
                    {
                        label: data.governor2.name,
                        data: data.governor2.stats,
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231, 76, 60, 0.2)',
                        fill: true
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        beginAtZero: true,
                        ticks: {
                            callback: value => value + '%'
                        }
                    }
                }
            }
        });

        // Update detailed stats
        document.getElementById('governor1Stats').innerHTML = `
            <h6>${data.governor1.name}</h6>
            <p>ID: ${data.governor1.details.id}</p>
            <p>Power: ${formatNumber(data.governor1.details.power)}</p>
            <p>Kill Points: ${formatNumber(data.governor1.details.killPoints)}</p>
            <p>T4/T5 Kills: ${formatNumber(data.governor1.details.t4t5Kills)}</p>
            <p>Deads: ${formatNumber(data.governor1.details.deads)}</p>
            <p>Helps: ${formatNumber(data.governor1.details.helps)}</p>
            <p>Alliance: ${data.governor1.details.alliance}</p>
        `;

        document.getElementById('governor2Stats').innerHTML = `
            <h6>${data.governor2.name}</h6>
            <p>ID: ${data.governor2.details.id}</p>
            <p>Power: ${formatNumber(data.governor2.details.power)}</p>
            <p>Kill Points: ${formatNumber(data.governor2.details.killPoints)}</p>
            <p>T4/T5 Kills: ${formatNumber(data.governor2.details.t4t5Kills)}</p>
            <p>Deads: ${formatNumber(data.governor2.details.deads)}</p>
            <p>Helps: ${formatNumber(data.governor2.details.helps)}</p>
            <p>Alliance: ${data.governor2.details.alliance}</p>
        `;
    } catch (error) {
        console.error('Error comparing governors:', error);
    }
}

// Fetch and display alliance rankings
async function fetchAllianceRankings() {
    try {
        const response = await fetch('/api/alliances/top');
        const data = await response.json();
        
        const tbody = document.querySelector('#alliancesTable tbody');
        tbody.innerHTML = '';
        
        data.forEach(alliance => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${alliance.name}</td>
                <td>${alliance.members}</td>
                <td>${formatNumber(alliance.total_power)}</td>
                <td>${formatNumber(alliance.avg_power)}</td>
                <td>${formatNumber(alliance.avg_kp)}</td>
                <td>${formatNumber(alliance.t4t5_kills)}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error('Error fetching alliance rankings:', error);
    }
}

// Fetch and display activity scores
async function fetchActivityScores() {
    try {
        const days = document.getElementById('activityDays').value;
        const response = await fetch(`/api/governors/activity/${days}`);
        const data = await response.json();
        
        const tbody = document.querySelector('#activityTable tbody');
        tbody.innerHTML = '';
        
        data.forEach((gov, index) => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${index + 1}</td>
                <td>${gov.name}</td>
                <td>${gov.alliance || '-'}</td>
                <td>${gov.activity_score.toFixed(2)}</td>
                <td>${gov.power_score.toFixed(2)}</td>
                <td>${gov.kp_score.toFixed(2)}</td>
                <td>${gov.help_score.toFixed(2)}</td>
                <td>${gov.rss_score.toFixed(2)}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error('Error fetching activity scores:', error);
    }
}

// Show governor growth prediction
async function showPrediction(governorId) {
    try {
        const response = await fetch(`/api/governors/predict/${governorId}`);
        const data = await response.json();
        
        const ctx = document.getElementById('predictionChart').getContext('2d');
        
        if (predictionChart) {
            predictionChart.destroy();
        }
        
        predictionChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.dates,
                datasets: [
                    {
                        label: 'Historical Power',
                        data: data.historical,
                        borderColor: '#3498db',
                        pointRadius: 2
                    },
                    {
                        label: 'Predicted Power',
                        data: data.predicted,
                        borderColor: '#2ecc71',
                        borderDash: [5, 5],
                        pointRadius: 0
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });
        
        document.getElementById('predictionStats').innerHTML = `
            <p>Predicted 30-day growth: ${formatNumber(data.growth_30d)}</p>
            <p>Confidence score: ${(data.confidence * 100).toFixed(1)}%</p>
        `;
        
        const modal = new bootstrap.Modal(document.getElementById('predictionModal'));
        modal.show();
    } catch (error) {
        console.error('Error showing prediction:', error);
    }
}