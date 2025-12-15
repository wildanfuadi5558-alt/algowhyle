BASE_HEAD = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Manajemen Mahasiswa | Dashboard Modern</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css">
  <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&family=Fira+Code:wght@400;600&display=swap" rel="stylesheet">
  
  <style>
    :root {
      --primary: #6366f1;
      --primary-dark: #4f46e5;
      --secondary: #00d4ff;
      --accent: #ec4899;
      --success: #10b981;
      --warning: #f59e0b;
      --danger: #ef4444;
      --light-bg: #f8fafc;
      --dark-bg: #0f172a;
    }

    * { margin: 0; padding: 0; box-sizing: border-box; }

    body {
      font-family: 'Poppins', sans-serif;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      min-height: 100vh;
      transition: background 0.3s ease;
      color: white;
    }

    body.dark-mode {
      background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
      color: #ffffff; /* ensure font is white in dark mode */
    }

    body.light-mode {
      background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
      color: #1e293b;
    }

    /* Glassmorphism */
    .card, .glass {
      background: rgba(255, 255, 255, 0.1);
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.2);
      border-radius: 15px;
      box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
      transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    body.dark-mode .card, body.dark-mode .glass {
      background: rgba(30, 41, 59, 0.5);
      border-color: rgba(148, 163, 184, 0.2);
    }

    .card:hover, .glass:hover {
      transform: translateY(-5px);
      box-shadow: 0 12px 48px rgba(0, 0, 0, 0.15);
    }

    /* Navbar */
    .navbar {
      background: linear-gradient(135deg, rgba(99, 102, 241, 0.8) 0%, rgba(139, 92, 246, 0.8) 100%) !important;
      backdrop-filter: blur(10px);
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
      border-bottom: 1px solid rgba(255, 255, 255, 0.2);
    }

    body.dark-mode .navbar {
      background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(51, 65, 85, 0.9) 100%) !important;
    }

    /* Sidebar */
    .sidebar {
      display: none; /* hidden by default to center main content */
    }

    body.dark-mode .sidebar {
      background: rgba(30, 41, 59, 0.3);
      border-color: rgba(148, 163, 184, 0.1);
    }

    .sidebar.hidden {
      transform: translateX(-100%);
    }

    .sidebar-item {
      padding: 15px 20px;
      color: inherit;
      text-decoration: none;
      display: flex;
      align-items: center;
      gap: 12px;
      transition: all 0.2s ease;
      border-left: 3px solid transparent;
    }

    .sidebar-item:hover {
      background: rgba(99, 102, 241, 0.2);
      padding-left: 25px;
      border-left-color: #6366f1;
    }

    /* Main Content */
    .main-content {
      margin: 70px auto 0 auto; /* center horizontally */
      max-width: 1100px;
      padding: 30px;
      transition: all 0.3s ease;
    }

    @media (max-width: 768px) {
      .main-content { margin-left: 0; }
      .sidebar { width: 240px; }
    }

    /* Stat Cards */
    .stat-card {
      padding: 25px;
      border-radius: 15px;
      background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
      color: white;
      overflow: hidden;
      position: relative;
      border: none;
      box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
    }

    .stat-card::before {
      content: '';
      position: absolute;
      top: -50%;
      right: -50%;
      width: 200px;
      height: 200px;
      background: rgba(255, 255, 255, 0.1);
      border-radius: 50%;
    }

    .stat-card.success { background: linear-gradient(135deg, #10b981 0%, #059669 100%); }
    .stat-card.info { background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%); }
    .stat-card.warning { background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); }

    .stat-number {
      font-size: 2.5rem;
      font-weight: 700;
      margin: 10px 0;
      position: relative;
      z-index: 1;
    }

    .stat-label {
      font-size: 0.95rem;
      opacity: 0.9;
      position: relative;
      z-index: 1;
    }

    .stat-icon {
      font-size: 2rem;
      opacity: 0.3;
      position: absolute;
      right: 20px;
      top: 20px;
    }

    /* Buttons */
    .btn {
      border-radius: 10px;
      padding: 10px 20px;
      font-weight: 600;
      transition: all 0.3s ease;
      border: none;
    }

    .btn-primary {
      background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
      color: white;
    }

    .btn-primary:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
      color: white;
    }

    /* Forms */
    .form-control, .form-select {
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: inherit;
      border-radius: 10px;
      padding: 12px 15px;
      transition: all 0.3s ease;
    }

    .form-control:focus, .form-select:focus {
      background: rgba(255, 255, 255, 0.15);
      border-color: #6366f1;
      box-shadow: 0 0 0 0.2rem rgba(99, 102, 241, 0.25);
      color: inherit;
    }

    body.dark-mode .form-control,
    body.dark-mode .form-select {
      background: rgba(30, 41, 59, 0.5);
    }

    .form-label {
      font-weight: 600;
      margin-bottom: 8px;
      color: inherit;
    }

    /* Tables */
    .table {
      color: inherit;
    }

    .table thead {
      background: linear-gradient(135deg, rgba(99, 102, 241, 0.3) 0%, rgba(139, 92, 246, 0.3) 100%);
      border-bottom: 2px solid rgba(99, 102, 241, 0.2);
    }

    .table tbody tr {
      transition: all 0.2s ease;
    }

    .table tbody tr:hover {
      background: rgba(99, 102, 241, 0.1);
    }

    /* Animations */
    @keyframes slideInDown {
      from { opacity: 0; transform: translateY(-20px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes fadeIn {
      from { opacity: 0; }
      to { opacity: 1; }
    }

    .animate-slide-down {
      animation: slideInDown 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
    }

    .alert {
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.2);
      border-radius: 12px;
      backdrop-filter: blur(10px);
    }

    /* Dark Mode Toggle */
    .theme-toggle {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.2);
      border-radius: 20px;
      padding: 5px 10px;
      cursor: pointer;
      transition: all 0.3s ease;
      color: inherit;
    }

    .theme-toggle:hover {
      background: rgba(255, 255, 255, 0.2);
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
      width: 8px;
    }

    ::-webkit-scrollbar-track {
      background: rgba(255, 255, 255, 0.05);
    }

    ::-webkit-scrollbar-thumb {
      background: rgba(99, 102, 241, 0.5);
      border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
      background: rgba(99, 102, 241, 0.7);
    }
  </style>
</head>

<body class="light-mode">
<nav class="navbar navbar-expand-lg sticky-top">
  <div class="container-fluid px-4">
    <a class="navbar-brand fw-bold" href="/" style="color: white;">
      <i class="bi bi-mortarboard-fill"></i> Manajemen Mahasiswa
    </a>
    <div class="d-flex gap-2 align-items-center">
      <div class="theme-toggle" onclick="toggleDarkMode()" title="Ganti Tema">
        <i class="bi bi-moon-fill"></i>
        <span id="theme-text" style="font-size: 0.85rem;">Gelap</span>
      </div>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" style="color: white; border-color: rgba(255,255,255,0.5);">
        <span class="navbar-toggler-icon"></span>
      </button>
    </div>
  </div>
</nav>

<div class="main-content animate-slide-down">
"""

BASE_FOOT = """
</div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
<script>
  function toggleDarkMode() {
    const body = document.body;
    const isDark = body.classList.contains('dark-mode');
    const themeText = document.getElementById('theme-text');
    
    if (isDark) {
      body.classList.remove('dark-mode');
      body.classList.add('light-mode');
      localStorage.setItem('theme', 'light');
      themeText.textContent = 'Gelap';
    } else {
      body.classList.remove('light-mode');
      body.classList.add('dark-mode');
      localStorage.setItem('theme', 'dark');
      themeText.textContent = 'Terang';
    }
  }

  // Load saved theme
  window.addEventListener('load', function() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    const body = document.body;
    const themeText = document.getElementById('theme-text');
    
    body.classList.remove('light-mode', 'dark-mode');
    body.classList.add(savedTheme + '-mode');
    themeText.textContent = savedTheme === 'dark' ? 'Terang' : 'Gelap';
  });
</script>
</body>
</html>
"""

FLASH_BLOCK = """
{% with messages = get_flashed_messages(with_categories=true) %}
  {% if messages %}
    {% for cat, msg in messages %}
      <div class="alert alert-{{ 'success' if cat=='success' else 'danger' }} alert-dismissible fade show mt-3" role="alert">
        <i class="bi bi-{{ 'check-circle-fill' if cat=='success' else 'exclamation-circle-fill' }}"></i> {{ msg }}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
      </div>
    {% endfor %}
  {% endif %}
{% endwith %}
"""
