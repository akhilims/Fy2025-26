// Ace Divino AOA Financial Audit Dashboard JS
// All financial figures mathematically verified from Audited Statements FY 2025-26

document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    initCalculator();
});

// Chart Instances
let expenseDonutChart, incomeBarChart, fmBreakdownChart, assetFundChart;

function initCharts() {
    // Global Chart Defaults for Dark Theme
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.font.size = 12;

    // -------------------------------------------------------------
    // Chart 1: Expenditure Allocation Donut Chart
    // -------------------------------------------------------------
    const ctxExpense = document.getElementById('expenseDonutChart').getContext('2d');
    expenseDonutChart = new Chart(ctxExpense, {
        type: 'doughnut',
        data: {
            labels: [
                'Facility Management & CAM (71.5%)',
                'Electricity Common Area (14.9%)',
                'Establishment & Misc (3.4%)',
                'DG Servicing & Check (2.9%)',
                'Civil & Interiors Works (2.5%)',
                'Mandir & Festivals (2.1%)',
                'Water Tanker Charges (2.1%)',
                'Depr, Salary, Legal (0.6%)'
            ],
            datasets: [{
                data: [
                    20498394, // FM & CAM
                    4264018,  // Electricity
                    963785,   // Establishment
                    833947,   // DG Check
                    710673,   // Civil & Interiors
                    600485,   // Mandir & Festivals
                    593169,   // Water Charges
                    184771    // Depr, Salary, Legal
                ],
                backgroundColor: [
                    '#6366f1', // Indigo
                    '#38bdf8', // Blue
                    '#a855f7', // Purple
                    '#f59e0b', // Amber
                    '#ec4899', // Pink
                    '#10b981', // Emerald
                    '#14b8a6', // Teal
                    '#64748b'  // Slate
                ],
                borderWidth: 2,
                borderColor: '#121826'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        boxWidth: 12,
                        padding: 12,
                        font: { size: 11 }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const val = context.raw || 0;
                            return ' ' + context.label.split(' (')[0] + ': ₹ ' + val.toLocaleString('en-IN');
                        }
                    }
                }
            },
            cutout: '68%'
        }
    });

    // -------------------------------------------------------------
    // Chart 2: Revenue Streams Bar Chart
    // -------------------------------------------------------------
    const ctxIncome = document.getElementById('incomeBarChart').getContext('2d');
    incomeBarChart = new Chart(ctxIncome, {
        type: 'bar',
        data: {
            labels: [
                'Maintenance Charges (Members)',
                'GST Applicable Services',
                'DG Recharge Income',
                'Event Donations & Contrib.',
                'Mandir Dan Petti & Ads',
                'CAM Late Fees & Misc'
            ],
            datasets: [{
                label: 'Realized Income (₹)',
                data: [
                    26843281, // Maintenance
                    2218447,  // GST Services
                    1308439,  // DG Recharge
                    462072,   // Donations
                    266595,   // Non-member & Dan Petti
                    92805     // Late fees & RFID
                ],
                backgroundColor: [
                    '#10b981',
                    '#38bdf8',
                    '#f59e0b',
                    '#a855f7',
                    '#ec4899',
                    '#64748b'
                ],
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ' Income: ₹ ' + context.raw.toLocaleString('en-IN');
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { font: { size: 10 } }
                },
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: {
                        callback: function(value) {
                            return '₹ ' + (value / 100000).toFixed(0) + ' L';
                        }
                    }
                }
            }
        }
    });

    // -------------------------------------------------------------
    // Chart 3: Facility Management Deep-Dive
    // -------------------------------------------------------------
    const ctxFM = document.getElementById('fmBreakdownChart').getContext('2d');
    fmBreakdownChart = new Chart(ctxFM, {
        type: 'bar',
        data: {
            labels: [
                'FM Service Charges',
                'Security Manpower',
                'Equipment AMCs',
                'STP & WTP Ops',
                'Housekeeping',
                'Horticulture & CCTV'
            ],
            datasets: [{
                label: 'Expense Amount (₹)',
                data: [
                    10717533, // FM Service
                    4710594,  // Security
                    3919764,  // AMCs
                    619704,   // STP & WTP
                    291639,   // Housekeeping
                    238961    // Horticulture & CCTV
                ],
                backgroundColor: 'rgba(99, 102, 241, 0.8)',
                hoverBackgroundColor: '#6366f1',
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ' Cost: ₹ ' + context.raw.toLocaleString('en-IN');
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: {
                        callback: function(value) {
                            return '₹ ' + (value / 100000).toFixed(0) + ' L';
                        }
                    }
                },
                y: { grid: { display: false } }
            }
        }
    });

    // -------------------------------------------------------------
    // Chart 4: Assets & Key Reserves Overview
    // -------------------------------------------------------------
    const ctxAsset = document.getElementById('assetFundChart').getContext('2d');
    assetFundChart = new Chart(ctxAsset, {
        type: 'bar',
        data: {
            labels: [
                'Bank Liquidity (Cash+FDs)',
                'Outstanding Resident Dues',
                'IFMS Builder Pending',
                'Sinking Reserve Fund',
                'Net Fixed Assets WDV'
            ],
            datasets: [{
                label: 'Balance (₹)',
                data: [
                    26755909, // Bank & FDs
                    12215316, // Resident Dues
                    54376803, // IFMS Pending
                    966686,   // Sinking Fund
                    722105    // Fixed Assets
                ],
                backgroundColor: [
                    '#38bdf8', // Liquid Bank
                    '#f59e0b', // Resident Dues
                    '#ef4444', // IFMS Pending
                    '#10b981', // Sinking Reserve
                    '#a855f7'  // Fixed Assets
                ],
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ' Balance: ₹ ' + context.raw.toLocaleString('en-IN');
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { font: { size: 10 } }
                },
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: {
                        callback: function(value) {
                            return '₹ ' + (value / 10000000).toFixed(1) + ' Cr';
                        }
                    }
                }
            }
        }
    });
}

// -------------------------------------------------------------
// Dues Recovery Simulator
// -------------------------------------------------------------
function initCalculator() {
    const slider = document.getElementById('recoveryRange');
    const percentText = document.getElementById('recoveryPercentText');
    const projectedAddition = document.getElementById('projectedAddition');
    const newBankReserves = document.getElementById('newBankReserves');

    const totalOutstandingDues = 12215315.62;
    const currentBankLiquidity = 26755909.36;

    slider.addEventListener('input', (e) => {
        const percent = parseFloat(e.target.value);
        percentText.textContent = percent + '%';

        const addedCash = totalOutstandingDues * (percent / 100);
        const newTotal = currentBankLiquidity + addedCash;

        projectedAddition.textContent = '₹ ' + Math.round(addedCash).toLocaleString('en-IN');
        newBankReserves.textContent = '₹ ' + Math.round(newTotal).toLocaleString('en-IN');
    });
}

// -------------------------------------------------------------
// Navigation Tabs Switching
// -------------------------------------------------------------
function switchTab(tabId) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));

    const activeBtn = Array.from(document.querySelectorAll('.tab-btn')).find(btn => btn.getAttribute('onclick').includes(tabId));
    if (activeBtn) activeBtn.classList.add('active');

    const targetContent = document.getElementById(tabId);
    if (targetContent) targetContent.classList.add('active');
}

// -------------------------------------------------------------
// Live Table Search Filter
// -------------------------------------------------------------
function filterTables() {
    const query = document.getElementById('tableSearch').value.toLowerCase().trim();
    const activeTab = document.querySelector('.tab-content.active');
    if (!activeTab) return;

    // Filter table rows
    const rows = activeTab.querySelectorAll('.data-table tbody tr');
    rows.forEach(row => {
        if (row.classList.contains('group-header')) return; // keep group headers
        const text = row.textContent.toLowerCase();
        if (text.includes(query)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });

    // Filter schedule boxes
    const schedBoxes = activeTab.querySelectorAll('.schedule-box');
    schedBoxes.forEach(box => {
        const text = box.textContent.toLowerCase();
        if (text.includes(query)) {
            box.style.display = '';
        } else {
            box.style.display = 'none';
        }
    });

    // Filter note cards
    const noteCards = activeTab.querySelectorAll('.note-card');
    noteCards.forEach(card => {
        const text = card.textContent.toLowerCase();
        if (text.includes(query)) {
            card.style.display = '';
        } else {
            card.style.display = 'none';
        }
    });
}
