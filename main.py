
from flask import Flask, request, redirect, url_for, render_template_string, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from typing import List, Optional, Tuple, Callable, Any

from data_io import load_students, save_students, load_users, save_users, ensure_sample_data
from algorithms import linear_search, merge_sort, apply_sort
from templates import BASE_HEAD, BASE_FOOT, FLASH_BLOCK
from auth import login_required
from statistics import get_statistics
from filters import filter_data, get_unique_values
import json

app = Flask(__name__)
app.secret_key = "ubah-ini-dengan-aman-2025"

# ----------------- Routes: Halaman Pertama (Login + Quick Search) -----------------
@app.route("/", methods=["GET"])
def root():
    # arahkan ke halaman login (yang juga menampilkan quick search)
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    """
    Halaman pertama: Login sederhana + Quick search (tanpa login)
    Terdapat link ke halaman register.
    """
    if request.method == "POST":
        if request.form.get("action") == "login":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            users = load_users()
            for u in users:
                if u.get("username") == username and check_password_hash(u.get("password",""), password):
                    session["logged_in"] = True
                    session["username"] = username
                    flash("Login berhasil.", "success")
                    return redirect(url_for("students"))
            flash("Username atau password salah.", "error")
            return redirect(url_for("login"))
        elif request.form.get("action") == "search":
            # Quick search by NIM or Nama (bisa digunakan tanpa login)
            key = request.form.get("key", "").strip()
            method = request.form.get("search_method", "linear")
            if not key:
                flash("Input pencarian tidak boleh kosong.", "error")
                return redirect(url_for("login"))
            data = load_students()
            # pilih strategi sederhana (hanya linear & binary via merge_sort)
            if method == "binary":
                data_sorted = merge_sort(data, lambda x: x.get("nim",""))
            else:
                data_sorted = data
            res = linear_search(data_sorted, key, lambda x: x.get("nim","")) if method == "linear" else linear_search(data_sorted, key, lambda x: x.get("nim",""))
            result_item = None
            if res:
                result_item = res[1]
            else:
                # fallback cari nama mengandung
                kl = key.lower()
                for it in data_sorted:
                    if kl in str(it.get("nama","")).lower():
                        result_item = it
                        break
            html = BASE_HEAD + "<h2>Hasil Pencarian Cepat</h2>" + FLASH_BLOCK + """
              <div class="card p-3">
              {% if result %}
                <p><strong>NIM:</strong> {{ result['nim'] }}</p>
                <p><strong>Nama:</strong> {{ result['nama'] }}</p>
                <p><strong>Kelas:</strong> {{ result.get('kelas','-') }}</p>
                <p><strong>Jurusan:</strong> {{ result.get('jurusan','-') }}</p>
                <p><strong>IPK:</strong> {{ result.get('ipk','-') }}</p>
              {% else %}
                <p class="text-danger">Data tidak ditemukan.</p>
              {% endif %}
              <a href="{{ url_for('login') }}" class="btn btn-dark mt-2">Kembali</a>
              </div>
            """ + BASE_FOOT
            return render_template_string(html, result=result_item)
    # GET -> render login + quick search UI
    html = BASE_HEAD + """
      <div class="row">
        <div class="col-md-6">
          <div class="card p-4 mb-3">
            <h4 class="mb-3">Login</h4>
            """ + FLASH_BLOCK + """
            <form method="POST">
              <input type="hidden" name="action" value="login">
              <div class="mb-2">
                <label class="form-label">Username</label>
                <input name="username" class="form-control" placeholder="username" required>
              </div>
              <div class="mb-2">
                <label class="form-label">Password</label>
                <input name="password" type="password" class="form-control" placeholder="password" required>
              </div>
              <div class="d-flex gap-2">
                <button class="btn btn-primary">Login</button>
                <a href="{{ url_for('register') }}" class="btn btn-outline-success">Register</a>
                <a href="{{ url_for('dashboard') }}" class="btn btn-outline-info">Dashboard</a>
                <a href="{{ url_for('students') }}" class="btn btn-outline-dark">Data</a>
              </div>
            </form>
          </div>
        </div>

        <div class="col-md-6">
          <div class="card p-4 mb-3">
            <h4 class="mb-3">Pencarian Cepat</h4>
            <form method="POST">
              <input type="hidden" name="action" value="search">
              <div class="input-group mb-2">
                <input name="key" class="form-control" placeholder="Cari NIM atau Nama..." />
                <select name="search_method" class="form-select" style="max-width:160px">
                  <option value="linear">Linear</option>
                  <option value="binary">Binary (memerlukan NIM terurut)</option>
                </select>
                <button class="btn btn-dark">Cari</button>
              </div>
            </form>
            <p class="text-muted small">Gunakan pencarian cepat untuk melihat 1 data tanpa harus login.</p>
          </div>
        </div>
      </div>
    """ + BASE_FOOT
    return render_template_string(html)

# ----------------- Register -----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","").strip()
        if not username or not password:
            flash("Username dan password wajib diisi.", "error")
            return redirect(url_for("register"))
        users = load_users()
        if any(u.get("username") == username for u in users):
            flash("Username sudah terdaftar.", "error")
            return redirect(url_for("register"))
        users.append({"username": username, "password": generate_password_hash(password)})
        save_users(users)
        flash("Registrasi berhasil. Silakan login.", "success")
        return redirect(url_for("login"))
    html = BASE_HEAD + """
      <div class="card p-4" style="max-width:520px; margin:auto;">
        <h4 class="mb-3">Register Akun</h4>
        """ + FLASH_BLOCK + """
        <form method="POST">
          <div class="mb-2">
            <label class="form-label">Username</label>
            <input name="username" class="form-control" required>
          </div>
          <div class="mb-2">
            <label class="form-label">Password</label>
            <input name="password" type="password" class="form-control" required>
          </div>
          <div class="mt-3 d-flex gap-2">
            <button class="btn btn-success">Daftar</button>
            <a class="btn btn-outline-secondary" href="{{ url_for('login') }}">Batal</a>
          </div>
        </form>
      </div>
    """ + BASE_FOOT
    return render_template_string(html)

# ----------------- Profile User -----------------
@app.route("/profile")
@login_required
def profile():
    """Halaman profil user yang sedang login."""
    username = session.get("username")
    users = load_users()
    user = next((u for u in users if u.get("username") == username), None)
    
    html = BASE_HEAD + """
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2><i class="bi bi-person-circle"></i> Profil User</h2>
        <a href="{{ url_for('students') }}" class="btn btn-outline-secondary btn-sm">Kembali</a>
      </div>
      """ + FLASH_BLOCK + """
      
      <div class="row">
        <div class="col-md-6">
          <div class="card">
            <div class="card-header bg-light">
              <h5 class="mb-0"><i class="bi bi-info-circle"></i> Informasi Akun</h5>
            </div>
            <div class="card-body">
              <div class="mb-3">
                <label class="form-label">Username</label>
                <input class="form-control" value="{{ username }}" disabled>
              </div>
              <div class="alert alert-info" role="alert">
                <i class="bi bi-lock-fill"></i> Password tidak ditampilkan untuk keamanan.
              </div>
              <a href="{{ url_for('change_password') }}" class="btn btn-primary">
                <i class="bi bi-key-fill"></i> Ganti Password
              </a>
            </div>
          </div>
        </div>
      </div>
    """ + BASE_FOOT
    return render_template_string(html, username=username)

# ----------------- Change Password -----------------
@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    """Halaman untuk mengubah password."""
    username = session.get("username")
    
    if request.method == "POST":
        old_password = request.form.get("old_password", "").strip()
        new_password = request.form.get("new_password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()
        
        # Validasi
        if not old_password or not new_password or not confirm_password:
            flash("Semua field wajib diisi.", "error")
            return redirect(url_for("change_password"))
        
        if new_password != confirm_password:
            flash("Password baru tidak cocok dengan konfirmasi.", "error")
            return redirect(url_for("change_password"))
        
        if len(new_password) < 5:
            flash("Password minimal 5 karakter.", "error")
            return redirect(url_for("change_password"))
        
        # Verifikasi password lama
        users = load_users()
        user = next((u for u in users if u.get("username") == username), None)
        
        if not user or not check_password_hash(user.get("password", ""), old_password):
            flash("Password lama tidak sesuai.", "error")
            return redirect(url_for("change_password"))
        
        # Update password
        user["password"] = generate_password_hash(new_password)
        save_users(users)
        
        flash("Password berhasil diubah. Silakan login kembali.", "success")
        session.clear()
        return redirect(url_for("login"))
    
    html = BASE_HEAD + """
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2><i class="bi bi-key-fill"></i> Ganti Password</h2>
        <a href="{{ url_for('profile') }}" class="btn btn-outline-secondary btn-sm">Kembali</a>
      </div>
      """ + FLASH_BLOCK + """
      
      <div class="row">
        <div class="col-md-6">
          <div class="card">
            <div class="card-body">
              <form method="POST">
                <div class="mb-3">
                  <label class="form-label">Password Lama</label>
                  <input type="password" name="old_password" class="form-control" required>
                </div>
                <div class="mb-3">
                  <label class="form-label">Password Baru</label>
                  <input type="password" name="new_password" class="form-control" required>
                  <small class="form-text text-muted">Minimal 5 karakter</small>
                </div>
                <div class="mb-3">
                  <label class="form-label">Konfirmasi Password Baru</label>
                  <input type="password" name="confirm_password" class="form-control" required>
                </div>
                <div class="d-flex gap-2">
                  <button class="btn btn-primary" type="submit">Ganti Password</button>
                  <a href="{{ url_for('profile') }}" class="btn btn-outline-secondary">Batal</a>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    """ + BASE_FOOT
    return render_template_string(html)

# ----------------- Logout -----------------
@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah logout.", "success")
    return redirect(url_for("login"))

# ----------------- Dashboard -----------------
@app.route("/dashboard")
def dashboard():
    """Halaman dashboard dengan statistik, tren, dan diagram lingkaran data mahasiswa."""
    data = load_students()
    stats = get_statistics(data)
    
    # Persiapan data untuk Chart.js
    ipk_range_labels = list(stats["ipk_range_distribution"].keys())
    ipk_range_values = list(stats["ipk_range_distribution"].values())
    
    trend_labels = stats["ipk_trend"]["labels"]
    trend_values = stats["ipk_trend"]["values"]
    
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
        <div class="col-md-3">
          <div class="card bg-info text-white">
            <div class="card-body">
              <div class="card-title"><i class="bi bi-award-fill"></i> IPK Tertinggi</div>
              <h3>{{ "%.2f"|format(stats['ipk_tertinggi']) }}</h3>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-warning text-white">
            <div class="card-body">
              <div class="card-title"><i class="bi bi-graph-down-arrow"></i> IPK Terendah</div>
              <h3>{{ "%.2f"|format(stats['ipk_terendah']) }}</h3>
            </div>
          </div>
        </div>
      </div>
        <!-- Statistik Ringkas dengan Animated Counters -->
        <div class="row mb-4">
          <div class="col-md-3 mb-3">
            <div class="stat-card">
              <div class="stat-icon"><i class="bi bi-people-fill"></i></div>
              <div class="stat-label">Total Mahasiswa</div>
              <div class="stat-number" id="counter-total">{{ stats['total_mahasiswa'] }}</div>
            </div>
          </div>
          <div class="col-md-3 mb-3">
            <div class="stat-card success">
              <div class="stat-icon"><i class="bi bi-graph-up-arrow"></i></div>
              <div class="stat-label">Rata-rata IPK</div>
              <div class="stat-number" id="counter-avg">{{ "%.2f"|format(stats['rata_rata_ipk']) }}</div>
            </div>
          </div>
          <div class="col-md-3 mb-3">
            <div class="stat-card info">
              <div class="stat-icon"><i class="bi bi-award-fill"></i></div>
              <div class="stat-label">IPK Tertinggi</div>
              <div class="stat-number" id="counter-high">{{ "%.2f"|format(stats['ipk_tertinggi']) }}</div>
            </div>
          </div>
          <div class="col-md-3 mb-3">
            <div class="stat-card warning">
              <div class="stat-icon"><i class="bi bi-graph-down-arrow"></i></div>
              <div class="stat-label">IPK Terendah</div>
              <div class="stat-number" id="counter-low">{{ "%.2f"|format(stats['ipk_terendah']) }}</div>
            </div>
          </div>
        </div>
      <!-- Tren IPK -->
      <div class="row mb-4">
        <div class="col-md-8">
          <div class="card">
            <div class="card-header bg-light">
              <h5 class="mb-0"><i class="bi bi-graph-up-arrow"></i> Tren Rata-rata IPK per Batch</h5>
            </div>
            <div class="card-body">
              <canvas id="trendChart"></canvas>
            </div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="card">
            <div class="card-header bg-light">
              <h5 class="mb-0"><i class="bi bi-pie-chart"></i> Distribusi Range IPK</h5>
            </div>
            <div class="card-body">
              <canvas id="ipkChart"></canvas>
            </div>
          </div>
        </div>
      </div>

      <div class="mb-3">
        <a href="{{ url_for('students') }}" class="btn btn-outline-secondary">
          <i class="bi bi-arrow-left"></i> Kembali ke Data Mahasiswa
        </a>
      </div>

      <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
      <script>
        const colors = {
          ipk: ['#FF6B6B', '#FFB84D', '#51CF66', '#339AF0']
        };

        // Tren IPK Line Chart
        new Chart(document.getElementById('trendChart'), {
          type: 'line',
          data: {
            labels: {{ trend_labels|tojson }},
            datasets: [{
              label: 'Rata-rata IPK',
              data: {{ trend_values|tojson }},
              borderColor: '#0d6efd',
              backgroundColor: 'rgba(13, 110, 253, 0.1)',
              tension: 0.4,
              fill: true,
              borderWidth: 2,
              pointRadius: 5,
              pointBackgroundColor: '#0d6efd'
            }]
          },
          options: {
            responsive: true,
            plugins: {
              legend: { display: true, position: 'top' }
            },
            scales: {
              y: { min: 0, max: 4.0 }
            }
          }
        });

        // Diagram Range IPK
        new Chart(document.getElementById('ipkChart'), {
          type: 'doughnut',
          data: {
            labels: {{ ipk_range_labels|tojson }},
            datasets: [{
              data: {{ ipk_range_values|tojson }},
              backgroundColor: colors.ipk
            }]
          },
          options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
        });
      </script>
    """ + BASE_FOOT
    
    return render_template_string(html, 
                                 stats=stats,
                                 trend_labels=trend_labels,
                                 trend_values=trend_values,
                                 ipk_range_labels=ipk_range_labels,
                                 ipk_range_values=ipk_range_values)

# ----------------- Students list (halaman kedua) -----------------
@app.route("/students", methods=["GET", "POST"])
def students():
    """
    Halaman daftar mahasiswa: bisa diakses tanpa login.
    Untuk aksi tambah/edit/delete dan sort diperlukan login.
    Support filter data lanjutan.
    """
    data = load_students()
    
    # Ambil filter dari form jika ada
    filters = {
        "nama": request.form.get("filter_nama", "").strip() if request.method == "POST" else "",
        "nim": request.form.get("filter_nim", "").strip() if request.method == "POST" else "",
        "kelas": request.form.get("filter_kelas", "all") if request.method == "POST" else "all",
        "jurusan": request.form.get("filter_jurusan", "all") if request.method == "POST" else "all",
        "ipk_min": request.form.get("filter_ipk_min", "") if request.method == "POST" else "",
        "ipk_max": request.form.get("filter_ipk_max", "") if request.method == "POST" else "",
    }
    
    # Terapkan filter
    filtered_data = filter_data(data, filters)
    
    # Ambil nilai unik untuk dropdown filter
    kelas_list = get_unique_values(data, "kelas")
    jurusan_list = get_unique_values(data, "jurusan")
    
    html = BASE_HEAD + """
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h2>📘 Data Mahasiswa</h2>
        <div>
          {% if session.get('logged_in') %}
            <span class="me-2">Halo, {{ session.get('username') }}
              <a href="{{ url_for('profile') }}" class="btn btn-outline-info btn-sm ms-2">
                <i class="bi bi-person-circle"></i> Profil
              </a>
            </span>
            <a href="{{ url_for('logout') }}" class="btn btn-outline-danger btn-sm">Logout</a>
          {% else %}
            <a href="{{ url_for('login') }}" class="btn btn-outline-primary btn-sm">Login</a>
          {% endif %}
        </div>
      </div>
      """ + FLASH_BLOCK + """
      
      <div class="mb-2">
        <a href="{{ url_for('dashboard') }}" class="btn btn-info btn-sm me-2">
          <i class="bi bi-graph-up"></i> Dashboard
        </a>
        {% if session.get('logged_in') %}
          <a href="{{ url_for('add_student') }}" class="btn btn-primary">+ Tambah Mahasiswa</a>
        {% else %}
          <a href="{{ url_for('login') }}" class="btn btn-outline-secondary">Login untuk Tambah/Edit/Hapus</a>
        {% endif %}
      </div>

      <!-- Filter Data Lanjutan -->
      <div class="card p-3 mb-3 bg-light">
        <h6 class="mb-3" style="font-weight: 600; color: inherit;"><i class="bi bi-funnel"></i> Filter Data</h6>
        <form method="POST" class="row g-2">
          <div class="col-md-2">
            <input type="text" name="filter_nama" class="form-control form-control-sm" placeholder="Cari Nama..." value="{{ filter_nama }}">
          </div>
          <div class="col-md-2">
            <input type="text" name="filter_nim" class="form-control form-control-sm" placeholder="Cari NIM..." value="{{ filter_nim }}">
          </div>
          <div class="col-md-2">
            <select name="filter_kelas" class="form-select form-select-sm">
              <option value="all">Semua Kelas</option>
              {% for k in kelas_list %}
                <option value="{{ k }}" {% if filter_kelas == k %}selected{% endif %}>{{ k }}</option>
              {% endfor %}
            </select>
          </div>
          <div class="col-md-2">
            <select name="filter_jurusan" class="form-select form-select-sm">
              <option value="all">Semua Jurusan</option>
              {% for j in jurusan_list %}
                <option value="{{ j }}" {% if filter_jurusan == j %}selected{% endif %}>{{ j }}</option>
              {% endfor %}
            </select>
          </div>
          <div class="col-md-2">
            <div class="row g-1">
              <div class="col-6">
                <input type="number" name="filter_ipk_min" class="form-control form-control-sm" placeholder="IPK Min" step="0.01" min="0" max="4" value="{{ filter_ipk_min }}">
              </div>
              <div class="col-6">
                <input type="number" name="filter_ipk_max" class="form-control form-control-sm" placeholder="IPK Max" step="0.01" min="0" max="4" value="{{ filter_ipk_max }}">
              </div>
            </div>
          </div>
          <div class="col-md-2">
            <button type="submit" class="btn btn-primary btn-sm w-100">Filter</button>
          </div>
        </form>
        {% if filter_nama or filter_nim or (filter_kelas != 'all') or (filter_jurusan != 'all') or filter_ipk_min or filter_ipk_max %}
          <small class="text-muted d-block mt-2">Menampilkan {{ filtered_data|length }} dari {{ data|length }} data</small>
        {% endif %}
      </div>

      <div class="card p-3 mb-3">
        <form method="POST" action="{{ url_for('sort') }}" class="row g-2 align-items-center">
          <div class="col-auto">Urutkan berdasarkan:</div>
          <div class="col-auto">
            <select name="sort_key" class="form-select">
              <option value="nim">NIM</option>
              <option value="nama">Nama</option>
              <option value="ipk">IPK</option>
            </select>
          </div>
          <div class="col-auto">
            <select name="sort_method" class="form-select">
              <option value="merge">Merge</option>
              <option value="insertion">Insertion</option>
              <option value="bubble">Bubble</option>
              <option value="selection">Selection</option>
            </select>
          </div>
          <div class="col-auto">
            <select name="sort_order" class="form-select">
              <option value="asc">Ascending</option>
              <option value="desc">Descending</option>
            </select>
          </div>
          <div class="col-auto">
            <button class="btn btn-secondary">Urutkan & Simpan</button>
          </div>
        </form>
      </div>

      <div class="table-responsive">
        <table class="table table-bordered table-striped bg-white">
          <thead class="table-dark">
            <tr><th>NIM</th><th>Nama</th><th>Kelas</th><th>Jurusan</th><th>IPK</th><th>Aksi</th></tr>
          </thead>
          <tbody>
          {% for m in filtered_data %}
            <tr>
              <td>{{ m['nim'] }}</td>
              <td>{{ m['nama'] }}</td>
              <td>{{ m.get('kelas','-') }}</td>
              <td>{{ m.get('jurusan','-') }}</td>
              <td>{{ m.get('ipk','-') }}</td>
              <td>
                {% if session.get('logged_in') %}
                  <a href="{{ url_for('edit_student', nim=m['nim']) }}" class="btn btn-warning btn-sm">Edit</a>
                  <a href="{{ url_for('delete_student', nim=m['nim']) }}" class="btn btn-danger btn-sm" onclick="return confirm('Hapus data {{ m['nama'] }}?')">Hapus</a>
                {% else %}
                  <span class="text-muted small">Login untuk aksi</span>
                {% endif %}
              </td>
            </tr>
          {% endfor %}
          </tbody>
        </table>
      </div>
    """ + BASE_FOOT
    return render_template_string(html, 
                                 data=data,
                                 filtered_data=filtered_data,
                                 kelas_list=kelas_list,
                                 jurusan_list=jurusan_list,
                                 filter_nama=filters["nama"],
                                 filter_nim=filters["nim"],
                                 filter_kelas=filters["kelas"],
                                 filter_jurusan=filters["jurusan"],
                                 filter_ipk_min=filters["ipk_min"],
                                 filter_ipk_max=filters["ipk_max"])

# ----------------- Add Student -----------------
@app.route("/students/add", methods=["GET", "POST"])
@login_required
def add_student():
    if request.method == "POST":
        nim = request.form.get("nim","").strip()
        nama = request.form.get("nama","").strip()
        kelas = request.form.get("kelas","").strip()
        jurusan = request.form.get("jurusan","").strip()
        ipk = request.form.get("ipk","").strip()
        # validasi sederhana
        if not nim or not nama:
            flash("NIM dan Nama wajib diisi.", "error")
            return redirect(url_for("add_student"))
        data = load_students()
        if any(str(x.get("nim")) == str(nim) for x in data):
            flash("NIM sudah terdaftar.", "error")
            return redirect(url_for("add_student"))
        try:
            ipk_val = float(ipk) if ipk else None
        except Exception:
            flash("IPK harus berupa angka.", "error")
            return redirect(url_for("add_student"))
        entry = {"nim": nim, "nama": nama, "kelas": kelas, "jurusan": jurusan}
        if ipk != "":
            entry["ipk"] = ipk_val
        data.append(entry)
        save_students(data)
        flash("Mahasiswa berhasil ditambahkan.", "success")
        return redirect(url_for("students"))
    html = BASE_HEAD + """
      <div class="card p-3" style="max-width:720px; margin:auto;">
        <h4>Tambah Mahasiswa</h4>
        """ + FLASH_BLOCK + """
        <form method="POST">
          <div class="mb-2"><label class="form-label">NIM</label><input name="nim" class="form-control" required></div>
          <div class="mb-2"><label class="form-label">Nama</label><input name="nama" class="form-control" required></div>
          <div class="mb-2"><label class="form-label">Kelas</label><input name="kelas" class="form-control"></div>
          <div class="mb-2"><label class="form-label">Jurusan</label><input name="jurusan" class="form-control"></div>
          <div class="mb-2"><label class="form-label">IPK</label><input name="ipk" class="form-control" placeholder="contoh: 3.75"></div>
          <div class="mt-3"><button class="btn btn-primary">Simpan</button> <a href="{{ url_for('students') }}" class="btn btn-secondary">Batal</a></div>
        </form>
      </div>
    """ + BASE_FOOT
    return render_template_string(html)

# ----------------- Edit Student -----------------
@app.route("/students/edit/<nim>", methods=["GET", "POST"])
@login_required
def edit_student(nim):
    data = load_students()
    target = None
    for it in data:
        if str(it.get("nim")) == str(nim):
            target = it
            break
    if not target:
        flash("Data mahasiswa tidak ditemukan.", "error")
        return redirect(url_for("students"))
    if request.method == "POST":
        nama = request.form.get("nama","").strip()
        kelas = request.form.get("kelas","").strip()
        jurusan = request.form.get("jurusan","").strip()
        ipk = request.form.get("ipk","").strip()
        if not nama:
            flash("Nama wajib diisi.", "error")
            return redirect(url_for("edit_student", nim=nim))
        try:
            ipk_val = float(ipk) if ipk != "" else None
        except Exception:
            flash("IPK harus berupa angka.", "error")
            return redirect(url_for("edit_student", nim=nim))
        target["nama"] = nama
        target["kelas"] = kelas
        target["jurusan"] = jurusan
        if ipk != "":
            target["ipk"] = ipk_val
        else:
            if "ipk" in target:
                del target["ipk"]
        save_students(data)
        flash("Data berhasil diupdate.", "success")
        return redirect(url_for("students"))
    html = BASE_HEAD + """
      <div class="card p-3" style="max-width:720px; margin:auto;">
        <h4>Edit Mahasiswa</h4>
        """ + FLASH_BLOCK + """
        <form method="POST">
          <div class="mb-2"><label class="form-label">NIM (tidak dapat diubah)</label><input class="form-control" value="{{ m['nim'] }}" disabled></div>
          <div class="mb-2"><label class="form-label">Nama</label><input name="nama" class="form-control" value="{{ m['nama'] }}"></div>
          <div class="mb-2"><label class="form-label">Kelas</label><input name="kelas" class="form-control" value="{{ m.get('kelas','') }}"></div>
          <div class="mb-2"><label class="form-label">Jurusan</label><input name="jurusan" class="form-control" value="{{ m.get('jurusan','') }}"></div>
          <div class="mb-2"><label class="form-label">IPK</label><input name="ipk" class="form-control" value="{{ m.get('ipk','') }}"></div>
          <div class="mt-3"><button class="btn btn-warning">Update</button> <a href="{{ url_for('students') }}" class="btn btn-secondary">Batal</a></div>
        </form>
      </div>
    """ + BASE_FOOT
    return render_template_string(html, m=target)

# ----------------- Delete Student -----------------
@app.route("/students/delete/<nim>")
@login_required
def delete_student(nim):
    data = load_students()
    new_data = [m for m in data if str(m.get("nim")) != str(nim)]
    if len(new_data) == len(data):
        flash("Data tidak ditemukan.", "error")
    else:
        save_students(new_data)
        flash("Data berhasil dihapus.", "success")
    return redirect(url_for("students"))

# ----------------- Search (from students page) -----------------
@app.route("/students/search", methods=["POST"])
def students_search():
    key = request.form.get("key","").strip()
    method = request.form.get("search_method","linear")
    if not key:
        flash("Input pencarian tidak boleh kosong.", "error")
        return redirect(url_for("students"))
    data = load_students()
    if method == "binary":
        data_sorted = merge_sort(data, lambda x: x.get("nim",""))
    else:
        data_sorted = data
    res = linear_search(data_sorted, key, lambda x: x.get("nim",""))
    result_item = None
    if res:
        result_item = res[1]
    else:
        kl = key.lower()
        for it in data_sorted:
            if kl in str(it.get("nama","")).lower():
                result_item = it
                break
    html = BASE_HEAD + "<h2>Hasil Pencarian</h2>" + FLASH_BLOCK + """
      <div class="card p-3">
      {% if result %}
        <p><strong>NIM:</strong> {{ result['nim'] }}</p>
        <p><strong>Nama:</strong> {{ result['nama'] }}</p>
        <p><strong>Kelas:</strong> {{ result.get('kelas','-') }}</p>
        <p><strong>Jurusan:</strong> {{ result.get('jurusan','-') }}</p>
        <p><strong>IPK:</strong> {{ result.get('ipk','-') }}</p>
      {% else %}
        <p class="text-danger">Data tidak ditemukan.</p>
      {% endif %}
      <a href="{{ url_for('students') }}" class="btn btn-dark mt-2">Kembali</a>
      </div>
    """ + BASE_FOOT
    return render_template_string(html, result=result_item)

# ----------------- Sort (menyimpan hasil sort ke file) -----------------
@app.route("/students/sort", methods=["POST"])
@login_required
def sort():
    sort_key = request.form.get("sort_key","nim")
    sort_method = request.form.get("sort_method","merge")
    sort_order = request.form.get("sort_order","asc")
    data = load_students()
    key_getter = lambda x: x.get(sort_key,"")
    sorted_data = apply_sort(data, sort_method, key_getter, order=sort_order)
    save_students(sorted_data)
    flash(f"Data berhasil diurutkan menggunakan {sort_method} secara {sort_order}.", "success")
    return redirect(url_for("students"))

# ----------------- Run App -----------------
if __name__ == "__main__":
    ensure_sample_data()
    # note: debug=True untzuk development; matikan di produksi
    app.run(debug=True)
