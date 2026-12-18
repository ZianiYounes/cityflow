# run.ps1 - Lance le service ai (RAG) avec toute sa configuration.
# A placer dans services\ai et lancer depuis ce dossier :  .\run.ps1
# Si Windows bloque le script :  powershell -ExecutionPolicy Bypass -File .\run.ps1
#
# Prerequis qui doivent deja tourner :
#   - le conteneur Docker "cityflow-pgvector" (base vectorielle)
#   - Ollama (avec les modeles tires)
# L'ingestion des 250 docs ne se fait qu'une fois (voir README), pas ici.

$env:DATABASE_URL       = "postgresql://postgres:younes2026@localhost:5544/cityflow"
$env:USE_PGVECTOR       = "1"
$env:EMBED_BACKEND      = "ollama"
$env:OLLAMA_EMBED_MODEL = "mxbai-embed-large"   # ou "mxbai-embed-large"
$env:ANSWER_MODE        = "generative"         # ou "extractive"
$env:OLLAMA_GEN_MODEL   = "mistral"

Write-Host "Config posee (pgvector 5544 + Ollama $($env:OLLAMA_EMBED_MODEL) + generation $($env:OLLAMA_GEN_MODEL))." -ForegroundColor Green
Write-Host "Lancement du service ai..." -ForegroundColor Green
python app.py
