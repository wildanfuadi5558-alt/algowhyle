from flask import request, redirect, url_for, render_template_string, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from data_io import load_users, save_users
from templates import BASE_HEAD, BASE_FOOT, FLASH_BLOCK
from auth import login_required
from app import app

@app.route("/", methods=["GET"])
def root():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("action") == "login":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            users = load_users()
            for u in users:
                if u.get("username") == username and check_password_hash(u.get("password", ""), password):
                    session["logged_in"] = True
                    session["username"] = username
                    flash("Login berhasil.", "success")
                    return redirect(url_for("students"))
            flash("Username atau password salah.", "error")
            return redirect(url_for("login"))
        elif request.form.get("action") == "search":
            key = request.form.get("key", "").strip()
            method = request.form.get("search_method", "linear")
            if not key:
                flash("Input pencarian tidak boleh kosong.", "error")
                return redirect(url_for("login"))
            from data_io import load_students
            from algorithms import linear_search, merge_sort
            data = load_students()
            if method == "binary":
                data_sorted = merge_sort(data, lambda x: x.get("nim", ""))
            else:
                data_sorted = data
            res = linear_search(data_sorted, key, lambda x: x.get("nim", ""))
            result_item = None
            if res:
                result_item = res[1]
            else:
                kl = key.lower()
                for it in data_sorted:
                    if kl in str(it.get("nama", "")).lower():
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

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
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

@app.route("/profile")
@login_required
def profile():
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

@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    username = session.get("username")
    if request.method == "POST":
        old_password = request.form.get("old_password", "").strip()
        new_password = request.form.get("new_password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()
        users = load_users()
        user = next((u for u in users if u.get("username") == username), None)
        if not user:
            flash("User tidak ditemukan.", "error")
            return redirect(url_for("login"))
        if not check_password_hash(user.get("password",""), old_password):
            flash("Password lama tidak sesuai.", "error")
            return redirect(url_for("change_password"))
        if len(new_password) < 5:
            flash("Password baru minimal 5 karakter.", "error")
            return redirect(url_for("change_password"))
        if new_password != confirm_password:
            flash("Konfirmasi password tidak cocok.", "error")
            return redirect(url_for("change_password"))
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

@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah logout.", "success")
    return redirect(url_for("login"))
