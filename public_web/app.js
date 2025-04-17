// Format numbers to be more readable
function formatNumber(num) {
    if (num === null || num === undefined) return '0';
    if (typeof num === 'string') num = parseInt(num);
    if (isNaN(num)) return '0';
    return num.toLocaleString('en-US');
}

// Format numbers for KVK changes
function formatChange(num) {
    const abs = Math.abs(num);
    const formatted = abs >= 1_000_000_000 
        ? (abs / 1_000_000_000).toFixed(1) + 'B'
        : abs >= 1_000_000 
        ? (abs / 1_000_000).toFixed(1) + 'M'
        : abs >= 1_000 
        ? (abs / 1_000).toFixed(1) + 'K'
        : abs.toString();
    return num >= 0 ? '+' + formatted : '-' + formatted;
}

// Chart instances
let trendsChart = null;
let kvkChart = null;
let comparisonChart = null;

// Pagination state
let currentPage = 0;
let totalGovernors = 0;
let governorsData = [];

// Fetch and populate KVK scan lists
async function loadKvkScans() {
    try {
        const response = await fetch('/api/kvk/scans');
        if (!response.ok) {
            throw new Error('Failed to fetch scans');
        }
        const scans = await response.json();
        
        const startSelect = document.getElementById('startScan');
        const endSelect = document.getElementById('endScan');
        
        // Clear existing options
        startSelect.innerHTML = '<option value="">Select start scan...</option>';
        endSelect.innerHTML = '<option value="">Select end scan...</option>';
        
        // Add scan options with readable format
        if (scans && scans.length > 0) {
            scans.forEach(scan => {
                const startOption = document.createElement('option');
                startOption.value = scan.id;
                startOption.textContent = scan.date;
                startSelect.appendChild(startOption);

                const endOption = document.createElement('option');
                endOption.value = scan.id;
                endOption.textContent = scan.date;
                endSelect.appendChild(endOption);
            });
        }
    } catch (error) {
        console.error('Error loading KVK scans:', error);
    }
}

// Initialize all data on page load
document.addEventListener('DOMContentLoaded', () => {
    fetchKingdomSummary();
    fetchKingdomTrends();
    fetchGovernorRankings();
    fetchKvKStats();
    fetchActivityScores();
    loadKvkScans();
    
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
    
    // Add event listener for compare button
    document.getElementById('compareScans').addEventListener('click', compareKvkScans);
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
            <td>${formatNumber(gov.t4t5_kills || 0)}</td>            <td>${formatNumber(gov.deads || 0)}</td>
            <td>${formatNumber(gov.helps || 0)}</td>
            <td>${gov.alliance || '-'}</td>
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
        // const response = await fetch('/api/kvk/current');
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
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: value => formatNumber(value)
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error fetching KvK stats:', error);
    }
}

// Compare governors
async function compareGovernors(gov1Value, gov2Value, gov1Type, gov2Type) {
    try {
        const response = await fetch('/api/governors/compare', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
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

// Compare KVK scans
async function compareKvkScans() {
    const startScanId = document.getElementById('startScan').value;
    const endScanId = document.getElementById('endScan').value;
    
    if (!startScanId || !endScanId) {
        alert('Please select both start and end scans');
        return;
    }
    
    try {
        const response = await fetch('/api/kvk/compare', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ startScanId, endScanId })
        });
        
        const data = await response.json(); // Try to parse JSON regardless of status

        if (!response.ok) {
            // Use error message from backend if available, otherwise use a default
            const errorMessage = data.error || 'Failed to compare scans';
            throw new Error(errorMessage);
        }
        
        // Show results section
        document.getElementById('kvkComparisonResults').style.display = 'block';
        
        // Update summary stats
        document.getElementById('totalPowerChange').textContent = formatChange(data.summary.totalPowerChange);
        document.getElementById('avgPowerChange').textContent = `Avg: ${formatChange(data.summary.averagePowerChange)}`;
        document.getElementById('totalKillsChange').textContent = formatChange(data.summary.totalKillsChange);
        document.getElementById('avgKillsChange').textContent = `Avg: ${formatChange(data.summary.averageKillsChange)}`;
        document.getElementById('totalT4T5Change').textContent = formatChange(data.summary.totalT4T5Change);
        document.getElementById('totalDeadsChange').textContent = formatChange(data.summary.totalDeadsChange);
        
        // Update alliance changes table
        const allianceTable = document.getElementById('allianceChangesTable');
        allianceTable.innerHTML = data.allianceChanges.map(alliance => `
            <tr>
                <td>${alliance.alliance}</td>
                <td>${formatChange(alliance.powerChange)}</td>
                <td>${formatChange(alliance.killsChange)}</td>
                <td>${alliance.endMembers} (${formatChange(alliance.memberChange)})</td>
            </tr>
        `).join('');
        
        // Update individual changes table
        const individualTable = document.getElementById('individualChangesTable');
        individualTable.innerHTML = data.individualChanges.map(gov => `
            <tr>
                <td>${gov.name}</td>
                <td>${gov.alliance || '-'}</td>
                <td>${formatChange(gov.powerChange)}</td>
                <td>${formatChange(gov.killsChange)}</td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Error comparing KVK scans:', error);
        // Display the specific error message from the caught error
        alert(`Failed to compare scans: ${error.message}`);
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

function loadScanData(scanId) {
    fetch(`/api/kvk/scans/${scanId}`)
        .then(response => response.json())
        .then(data => {
            // Update UI with scan data
            document.getElementById('scanInfo').textContent = `Scan from ${data.date}`;
            // Additional UI updates as needed
        })
        .catch(error => console.error('Error loading scan data:', error));
}

function loadScans() {
    fetch('/api/kvk/scans')
        .then(response => response.json())
        .then(scans => {
            const scanList = document.getElementById('scan-list');
            scanList.innerHTML = '';
            
            // Add a "Latest Scan" button at the top
            const latestButton = document.createElement('button');
            latestButton.textContent = 'Load Latest Scan';
            latestButton.className = 'scan-button latest';
            latestButton.onclick = () => loadLatestScan();
            scanList.appendChild(latestButton);
            
            // Add divider
            const divider = document.createElement('div');
            divider.className = 'divider';
            divider.textContent = '- or choose from previous scans -';
            scanList.appendChild(divider);
            
            // Add all scans
            scans.forEach(scan => {
                const button = document.createElement('button');
                button.textContent = `Scan from ${scan.date}`;
                button.className = 'scan-button';
                button.onclick = () => loadScanData(scan.id);
                scanList.appendChild(button);
            });
        })
        .catch(error => console.error('Error loading scans:', error));
}

function loadLatestScan() {
    fetch('/api/kvk/latest')
        .then(response => response.json())
        .then(scan => {
            if (scan.id) {
                loadScanData(scan.id);
            }
        })
        .catch(error => console.error('Error loading latest scan:', error));
}

