# ============================================================
#  CityFlow - cree toute l'arborescence (fichiers vides) + push GitHub
#  A lancer dans un dossier VIDE (ex. C:\Users\toi\Desktop\cityflow)
#  1) cree un repo "cityflow" sur github.com (vide)
#  2) mets son URL ci-dessous
#  3) clic droit sur ce fichier -> Executer avec PowerShell,
#     ou :  powershell -ExecutionPolicy Bypass -File .\create_cityflow.ps1
# ============================================================

$RepoUrl = "https://github.com/<ton-pseudo>/cityflow.git"   # <-- A MODIFIER

$files = @(
  ".env.example","README.md","docker-compose.yml","requirements-dev.txt","run_all.ps1",
  "docs/DEMO.md","docs/DOSSIER_OUTLINE.md",
  "docs/adr/ADR-000-stack.md","docs/adr/ADR-001-bases-de-donnees.md","docs/adr/ADR-002-microservices-gateway.md",
  "docs/graphql/.gitkeep","docs/openapi/.gitkeep",
  "frontend/README.md","frontend/index.html","frontend/package.json","frontend/vite.config.js",
  "frontend/src/App.jsx","frontend/src/api.js","frontend/src/main.jsx",
  "frontend/src/components/Chatbot.css","frontend/src/components/Chatbot.jsx",
  "frontend/src/components/Footer.css","frontend/src/components/Footer.jsx",
  "frontend/src/components/Layout.jsx",
  "frontend/src/components/Navbar.css","frontend/src/components/Navbar.jsx",
  "frontend/src/components/PaymentModal.css","frontend/src/components/PaymentModal.jsx",
  "frontend/src/components/Protected.jsx","frontend/src/components/RequireRole.jsx",
  "frontend/src/lib/api.js","frontend/src/lib/auth.jsx","frontend/src/lib/roles.js",
  "frontend/src/pages/Admin.css","frontend/src/pages/Admin.jsx","frontend/src/pages/Fleet.jsx",
  "frontend/src/pages/Login.css","frontend/src/pages/Login.jsx","frontend/src/pages/MapPage.jsx",
  "frontend/src/pages/NotFound.jsx","frontend/src/pages/Overview.jsx","frontend/src/pages/Sante.jsx",
  "frontend/src/pages/Trips.jsx",
  "frontend/src/styles/animations.css","frontend/src/styles/extra.css","frontend/src/styles/pages.css",
  "frontend/src/styles/theme.css","frontend/src/styles/ui.css",
  "gateway/nginx.conf",
  "lakehouse/README.md","lakehouse/requirements.txt",
  "lakehouse/pipelines/ingest.py","lakehouse/pipelines/ingest_local.py","lakehouse/pipelines/weekly_excel.py",
  "mobile/README.md","mobile/pubspec.yaml",
  "mobile/lib/api.dart","mobile/lib/config.dart","mobile/lib/main.dart","mobile/lib/models.dart",
  "mobile/lib/state.dart","mobile/lib/theme.dart","mobile/lib/widgets.dart",
  "mobile/lib/screens/active_trip_screen.dart","mobile/lib/screens/home_screen.dart",
  "mobile/lib/screens/login_screen.dart","mobile/lib/screens/profile_screen.dart",
  "mobile/lib/screens/trips_screen.dart","mobile/lib/screens/wallet_screen.dart",
  "observability/prometheus.yml","observability/grafana/README.md",
  "services/ai/Dockerfile","services/ai/README.md","services/ai/__init__.py","services/ai/agent.py",
  "services/ai/app.py","services/ai/rag.py","services/ai/requirements.txt","services/ai/security.py",
  "services/auth/Dockerfile","services/auth/README.md","services/auth/__init__.py","services/auth/app.py",
  "services/auth/db.py","services/auth/models.py","services/auth/requirements.txt","services/auth/routes.py","services/auth/security.py",
  "services/fleet/Dockerfile","services/fleet/README.md","services/fleet/__init__.py","services/fleet/app.py",
  "services/fleet/requirements.txt","services/fleet/schema.py","services/fleet/security.py",
  "services/payments/Dockerfile","services/payments/README.md","services/payments/__init__.py","services/payments/app.py",
  "services/payments/db.py","services/payments/models.py","services/payments/requirements.txt","services/payments/routes.py","services/payments/security.py",
  "services/stations/Dockerfile","services/stations/README.md","services/stations/__init__.py","services/stations/app.py",
  "services/stations/db.py","services/stations/models.py","services/stations/requirements.txt","services/stations/routes.py","services/stations/security.py",
  "services/storage/README.md","services/storage/app.py","services/storage/db.py","services/storage/models.py",
  "services/storage/requirements.txt","services/storage/security.py","services/storage/upload_demo.py",
  "services/trips/Dockerfile","services/trips/README.md","services/trips/__init__.py","services/trips/app.py",
  "services/trips/db.py","services/trips/models.py","services/trips/requirements.txt","services/trips/resilience.py","services/trips/routes.py","services/trips/security.py",
  "storage/README.md","storage/mongo/init_fleet.js","storage/postgres/001_init_cityflow.sql","storage/postgres/002_media.sql","storage/seed_big.py",
  "streaming/README.md","streaming/requirements.txt","streaming/consumers/alerts_consumer.py","streaming/jobs/alerts_job.py","streaming/producers/gps_producer.py",
  "tests/README.md","tests/test_auth_security.py","tests/test_smoke.py"
)

Write-Host "Creation de $($files.Count) fichiers vides..." -ForegroundColor Cyan
foreach ($f in $files) {
  New-Item -ItemType File -Path $f -Force | Out-Null
}

# .gitignore avec du contenu (pour ne pas pousser les fichiers lourds / secrets)
@"
.env
.venv/
node_modules/
__pycache__/
*.pyc
mobile/build/
mobile/.dart_tool/
lakehouse/lake/
lakehouse/exports/
minio.exe
dist/
"@ | Set-Content -Encoding UTF8 .gitignore

Write-Host "Arborescence creee." -ForegroundColor Green

# ---- Git + push ----
git init | Out-Null
git add .
git commit -m "init: arborescence CityFlow (fichiers vides)" | Out-Null
git branch -M main
git remote add origin $RepoUrl
git push -u origin main

Write-Host "`nTermine. Si le push demande un login, utilise ton TOKEN GitHub comme mot de passe." -ForegroundColor Yellow
