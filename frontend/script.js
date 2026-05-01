const API_BASE_URL = 'http://127.0.0.1:8000';
let revenueChartInstance = null;
let rawRevenueData = [];
let allCustomersData = [];

document.addEventListener('DOMContentLoaded', () => {
    checkHealth();
    fetchRegions();
    fetchRevenue();
    fetchCategories();
    fetchTopCustomers();

    document.getElementById('search-customer').addEventListener('input', filterCustomers);
    document.getElementById('filter-start').addEventListener('change', updateRevenueChart);
    document.getElementById('filter-end').addEventListener('change', updateRevenueChart);
});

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
    }
}

async function fetchRegions() {
    try {
        const res = await fetch(`${API_BASE_URL}/api/regions`);
        const data = await res.json();
        const container = document.getElementById('region-cards-container');
        container.innerHTML = '';
        data.forEach(region => {
            const card = document.createElement('div');
            card.className = 'card';
            card.innerHTML = `
                <h3>${region.region} Region</h3>
                <p>$${parseFloat(region.total_revenue).toLocaleString()}</p>
                <small>${region.number_of_customers} Customers</small>
            `;
            container.appendChild(card);
        });
    } catch (e) { console.error('Error regions', e); }
}

async function fetchRevenue() {
    try {
        const res = await fetch(`${API_BASE_URL}/api/revenue`);
        rawRevenueData = await res.json();
        updateRevenueChart();
    } catch (e) { console.error('Error revenue', e); }
}

function updateRevenueChart() {
    const start = document.getElementById('filter-start').value;
    const end = document.getElementById('filter-end').value;

    let filtered = rawRevenueData;
    if (start) filtered = filtered.filter(d => d.order_year_month >= start);
    if (end) filtered = filtered.filter(d => d.order_year_month <= end);

    const labels = filtered.map(d => d.order_year_month);
    const values = filtered.map(d => parseFloat(d.total_revenue));

    if (revenueChartInstance) revenueChartInstance.destroy();
    const ctx = document.getElementById('revenueChart').getContext('2d');
    revenueChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{ label: 'Revenue ($)', data: values, borderColor: '#1976d2', fill: false, tension: 0.1 }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });
}

async function fetchCategories() {
    try {
        const res = await fetch(`${API_BASE_URL}/api/categories`);
        const data = await res.json();
        const labels = data.map(d => d.category);
        const values = data.map(d => parseFloat(d.total_revenue));

        new Chart(document.getElementById('categoryChart').getContext('2d'), {
            type: 'doughnut',
            data: { labels: labels, datasets: [{ data: values, backgroundColor: ['#3498db', '#e74c3c', '#f1c40f', '#2ecc71'] }] },
            options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }
        });
    } catch (e) { console.error('Error categories', e); }
}

async function fetchTopCustomers() {
    try {
        const res = await fetch(`${API_BASE_URL}/api/top-customers`);
        allCustomersData = await res.json();
        renderCustomers(allCustomersData);
    } catch (e) {
        document.getElementById('customers-table-body').innerHTML = '<tr><td colspan="4" class="error-msg">Failed to load data</td></tr>';
    }
}

function filterCustomers(e) {
    const term = e.target.value.toLowerCase();
    const filtered = allCustomersData.filter(c => 
        (c.name && c.name.toLowerCase().includes(term)) || 
        (c.customer_id && c.customer_id.toLowerCase().includes(term))
    );
    renderCustomers(filtered);
}

function renderCustomers(data) {
    const tbody = document.getElementById('customers-table-body');
    tbody.innerHTML = '';
    if(data.length === 0) { tbody.innerHTML = '<tr><td colspan="4">No customers found.</td></tr>'; return; }
    
    data.forEach(c => {
        const churnStatus = (c.churned === true || c.churned === "True") ? '<span class="badge churned">Churned</span>' : '<span class="badge active">Active</span>';
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${c.name || 'Unknown'}</strong><br><small>${c.customer_id}</small></td>
            <td>${c.region || 'Unknown'}</td>
            <td>$${parseFloat(c.total_spend || 0).toLocaleString()}</td>
            <td>${churnStatus}</td>
        `;
        tbody.appendChild(tr);
    });
}
