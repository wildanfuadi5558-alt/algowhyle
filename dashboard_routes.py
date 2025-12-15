from flask import render_template_string, session, url_for
from app import app
from statistics import get_statistics
from data_io import load_students
from templates import BASE_HEAD, BASE_FOOT, FLASH_BLOCK
from auth import login_required

@app.route('/dashboard')
@login_required
def dashboard():
    data = load_students()
    stats = get_statistics(data)
    ipk_range_labels = list(stats['ipk_range_distribution'].keys())
    ipk_range_values = list(stats['ipk_range_distribution'].values())
    trend_labels = stats['ipk_trend']['labels']
    trend_values = stats['ipk_trend']['values']
    html = BASE_HEAD + """
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2><i class="bi bi-graph-up"></i> Dashboard Statistik</h2>
        <div>
          {% if session.get('logged_in') %}
            <span class="me-2">Halo, {{ session.get('username') }}</span>
            <a href="{{ url_for('logout') }}" class="btn btn-outline-danger btn-sm">Logout</a>
          {% else %}
            <a href="{{ url_for('login') }}" class="btn btn-outline-primary btn-sm">Login</a>
          {% endif %}
        </div>
      </div>
      """ + FLASH_BLOCK + """

      <!-- Statistik Ringkas -->
      <div class="row mb-4">
        <div class="col-md-3">
          <div class="card bg-primary text-white">
            <div class="card-body">
              <div class="card-title"><i class="bi bi-people-fill"></i> Total Mahasiswa</div>
              <h3>{{ stats['total_mahasiswa'] }}</h3>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-success text-white">
            <div class="card-body">
              <div class="card-title"><i class="bi bi-graph-up-arrow"></i> Rata-rata IPK</div>
              <h3>{{ "%.2f"|format(stats['rata_rata_ipk']) }}</h3>
            </div>
          </div>
        </div>
      </div>

      <div class="row">
        <div class="col-md-6">
          <div class="card p-3">
            <h5>Distribusi IPK</h5>
            <canvas id="pieChart"></canvas>
          </div>
        </div>
        <div class="col-md-6">
          <div class="card p-3">
            <h5>Tren Rata-rata IPK (batch)</h5>
            <canvas id="lineChart"></canvas>
          </div>
        </div>
      </div>

      <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
      <script>
        const pieCtx = document.getElementById('pieChart').getContext('2d');
        new Chart(pieCtx, {
          type: 'pie',
          data: {
            labels: {{ ipk_range_labels|tojson }},
            datasets: [{ data: {{ ipk_range_values|tojson }}, backgroundColor: ['#007bff','#28a745','#ffc107','#dc3545'] }]
          }
        });
        const lineCtx = document.getElementById('lineChart').getContext('2d');
        new Chart(lineCtx, {
          type: 'line',
          data: {
            labels: {{ trend_labels|tojson }},
            datasets: [{ label: 'Rata-rata IPK', data: {{ trend_values|tojson }}, borderColor: '#007bff', fill:false }]
          }
        });
      </script>
    """ + BASE_FOOT
    return render_template_string(html, stats=stats, trend_labels=trend_labels, trend_values=trend_values, ipk_range_labels=ipk_range_labels, ipk_range_values=ipk_range_values)
