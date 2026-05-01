const API_BASE_URL = 'http://127.0.0.1:8000';

// Wait for DOM to load before executing
document.addEventListener('DOMContentLoaded', () => {
    checkHealth();
    fetchRevenue();
    fetchTopCustomers();
    fetchSummary();
});

// 1. Check API Health
async function checkHealth() {
    const statusEl = document.getElementById('health-status');
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            statusEl.textContent = 'API Online';
            statusEl.classList.add('online');
        }
    } catch (error) {
        statusEl.textContent = 'API Offline';
        console.error('API is not running:', error);
    }
}

// 2. Fetch and render Revenue Chart
async function fetchRevenue() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/revenue`);
        const data = await response.json();
        
        const monthlyData = data.monthly_revenue;
        const labels = Object.keys(monthlyData);
        const values = Object.values(monthlyData);
        
        renderChart(labels, values);
    } catch (error) {
        console.error('Error fetching revenue:', error);
    }
}

function renderChart(labels, values) {
    const ctx = document.getElementById('revenueChart').getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Monthly Revenue ($)',
                data: values,
                borderColor: '#1976d2',
                backgroundColor: 'rgba(25, 118, 210, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'top' }
            },
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

// 3. Fetch and render Top Customers Table
async function fetchTopCustomers() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/top-customers`);
        const data = await response.json();
        
        const tbody = document.getElementById('customers-table-body');
        tbody.innerHTML = ''; // Clear existing content
        
        data.top_customers.forEach(customer => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${customer.customer_id}</td>
                <td>${customer.name}</td>
                <td>$${customer.total_spent.toLocaleString()}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error('Error fetching top customers:', error);
        document.getElementById('customers-table-body').innerHTML = '<tr><td colspan="3">Failed to load data.</td></tr>';
    }
}

// 4. Fetch Summary data
async function fetchSummary() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/summary`);
        const data = await response.json();
        
        document.getElementById('churn-count').textContent = data.churned_customers_count;
    } catch (error) {
        console.error('Error fetching summary:', error);
    }
}
