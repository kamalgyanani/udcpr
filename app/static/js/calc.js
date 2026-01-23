document.addEventListener('DOMContentLoaded', function() {
    const btnCalc = document.getElementById('btnCalculate');
    const form = document.getElementById('calcForm');

    // Chart instance
    let fsiChart = null;

    if (btnCalc) {
        btnCalc.addEventListener('click', function() {
            calculatePreview();
        });
    }

    // Also trigger on change of key inputs for "Real-time" feel if desired
    // const inputs = form.querySelectorAll('input, select');
    // inputs.forEach(input => {
    //     input.addEventListener('change', calculatePreview);
    // });

    function calculatePreview() {
        const formData = new FormData(form);
        const data = {};

        // Convert FormData to JSON object, handling types
        formData.forEach((value, key) => {
            if (key === 'is_redevelopment') {
                data[key] = true;
            } else if (['plot_area_m2', 'area_road_widening', 'area_reservation', 'road_width', 'asr_rate', 'construction_cost_sqft'].includes(key)) {
                data[key] = parseFloat(value) || 0;
            } else {
                data[key] = value;
            }
        });

        // Handle checkbox manual check (FormData might miss unchecked)
        if (!data.hasOwnProperty('is_redevelopment')) {
            data['is_redevelopment'] = document.getElementById('is_redev').checked;
        }

        fetch('/calculate_api', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(results => {
            updateResults(results);
        })
        .catch(error => console.error('Error:', error));
    }

    function updateResults(res) {
        // Helper to format currency/number
        const fmt = (n) => n.toLocaleString('en-IN', { maximumFractionDigits: 2 });

        document.getElementById('res_total_bua').innerText = fmt(res.total_bua_m2);
        document.getElementById('res_net_area').innerText = fmt(res.net_plot_area_m2);
        document.getElementById('res_base_bua').innerText = fmt(res.base_potential_bua);
        document.getElementById('res_road_bua').innerText = fmt(res.road_widening_bua);
        document.getElementById('res_ancillary_bua').innerText = fmt(res.ancillary_area);
        document.getElementById('res_total_cost').innerText = fmt(res.total_project_cost);

        updateChart(res);
    }

    function updateChart(res) {
        const ctx = document.getElementById('fsiChart').getContext('2d');

        if (fsiChart) {
            fsiChart.destroy();
        }

        fsiChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Base Potential', 'Road Widening Credit', 'Ancillary Area'],
                datasets: [{
                    data: [res.base_potential_bua, res.road_widening_bua, res.ancillary_area],
                    backgroundColor: [
                        '#0d6efd', // Blue
                        '#198754', // Green
                        '#ffc107'  // Yellow
                    ],
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                    },
                    title: {
                        display: true,
                        text: 'BUA Breakdown'
                    }
                }
            }
        });
    }
});
