document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('calcForm');
    if (!form) return;

    const inputs = form.querySelectorAll('input, select');
    let fsiChart = null;

    // Debounce function to prevent too many requests
    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    const calculate = async () => {
        // Collect data
        const formData = new FormData(form);
        const data = {};
        formData.forEach((value, key) => {
            data[key] = value;
        });

        // Handle checkbox explicitly
        data['is_redevelopment'] = document.getElementById('is_redevelopment').checked;

        try {
            const response = await fetch(window.location.href, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            if (response.ok) {
                const results = await response.json();
                updateUI(results);
            }
        } catch (error) {
            console.error('Calculation error:', error);
        }
    };

    const updateUI = (results) => {
        // Update Text Fields
        document.getElementById('res-net-area').textContent = formatNumber(results.net_plot_area_m2);
        document.getElementById('res-fsi').textContent = results.total_fsi_used.toFixed(2);
        document.getElementById('res-fsi-area').textContent = formatNumber(results.permissible_fsi_area);
        document.getElementById('res-anc-area').textContent = formatNumber(results.ancillary_area);
        document.getElementById('res-total-bua').textContent = formatNumber(results.total_bua_m2);

        document.getElementById('res-cost-premium').textContent = formatCurrency(results.premium_cost);
        document.getElementById('res-cost-ancillary').textContent = formatCurrency(results.ancillary_cost);
        document.getElementById('res-cost-land').textContent = formatCurrency(results.land_cost);
        document.getElementById('res-cost-const').textContent = formatCurrency(results.construction_cost);
        document.getElementById('res-total-cost').textContent = formatCurrency(results.total_project_cost);

        // Update Chart
        updateChart(results);
    };

    const formatNumber = (num) => {
        return num.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    };

    const formatCurrency = (num) => {
        // Indian format roughly or just standard locale
        return num.toLocaleString('en-IN', { maximumFractionDigits: 0 });
    };

    const updateChart = (results) => {
        const ctx = document.getElementById('fsiChart');
        if (!ctx) return;

        // Breakdown: Basic FSI, Premium FSI, TDR, Incentive (if any)
        // Note: The results object gives coefficients, but let's visualize Areas for impact
        // Or Coeffs. Let's do Areas.

        // We need to re-derive the breakdown area parts from coefficients for the chart
        // Basic Area = Basic FSI * Net Plot
        const basicArea = results.basic_fsi * results.net_plot_area_m2;
        const premiumArea = results.premium_fsi * results.net_plot_area_m2;
        const tdrArea = results.tdr * results.net_plot_area_m2;
        // Remainder to match permissible_fsi_area is Incentive + In-situ
        const otherArea = results.permissible_fsi_area - (basicArea + premiumArea + tdrArea);

        const data = {
            labels: ['Basic FSI', 'Premium FSI', 'TDR', 'Incentives/Other'],
            datasets: [{
                data: [basicArea, premiumArea, tdrArea, otherArea],
                backgroundColor: [
                    '#0d6efd', // Primary
                    '#198754', // Success
                    '#ffc107', // Warning
                    '#6610f2'  // Purple
                ],
                borderWidth: 0
            }]
        };

        if (fsiChart) {
            fsiChart.data = data;
            fsiChart.update();
        } else {
            fsiChart = new Chart(ctx, {
                type: 'doughnut',
                data: data,
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                boxWidth: 12
                            }
                        }
                    }
                }
            });
        }
    };

    // Attach listeners
    const debouncedCalc = debounce(calculate, 500);
    inputs.forEach(input => {
        input.addEventListener('input', debouncedCalc);
        input.addEventListener('change', debouncedCalc);
    });

    // Initial Run
    calculate();
});
