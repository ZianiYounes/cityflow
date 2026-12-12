# CityFlow -- lance les 6 microservices + le frontend, chacun dans sa fenetre.
# Usage :  .\run_all.ps1   (depuis le dossier cityflow)
# Prerequis : PostgreSQL (5433) et MongoDB demarres. Kafka/MinIO seulement pour
# la demo temps reel / data lake (voir README).

$root = $PSScriptRoot

function Svc($name, $port) {
  Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "cd '$root\services\$name'; `$env:PORT='$port'; python app.py"
  Start-Sleep -Milliseconds 400
}

Svc "auth"     8000
Svc "trips"    8002
Svc "payments" 8003
Svc "stations" 8004
Svc "fleet"    8005
Svc "ai"       8006
Svc "storage"  8007

# service interne gRPC (cours 3) : lance server.py, pas app.py
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\services\fraud'; python server.py"

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; npm run dev"

Write-Host ""
Write-Host "CityFlow demarre :"
Write-Host "  auth 8000 | trips 8002 | payments 8003 | stations 8004 | fleet 8005 | ai 8006 | storage 8007"
Write-Host "  fraud gRPC :50051   |   frontend http://localhost:5173"
