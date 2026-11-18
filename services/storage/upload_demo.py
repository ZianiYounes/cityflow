import requests

AUTH="http://localhost:8000"
STORAGE="http://localhost:8007"

tok=requests.post(f"{AUTH}/v1/auth/login",
                  json={"email": "admin@cityflow.local", "password":"admin"}).json()["access_token"]
h={"Authorization": f"Bearer {tok}"}

content = b"CityFlow - justificatif de trajet #123\nMontant : 2,50 EUR\nMerci !\n"
r = requests.post(f"{STORAGE}/v1/files", headers=h,
                  files={"file": ("recu_trajet_123.txt", content, "text/plain")},
                  data={"kind": "recu"})
print("UPLOAD :", r.status_code, r.json())
file_id = r.json()["id"]
meta = requests.get(f"{STORAGE}/v1/files/{file_id}", headers=h).json()
print("META (depuis PostgreSQL) :", {k: meta[k] for k in ("id", "bucket", "object_key", "size_bytes")})
print("URL de telechargement (depuis MinIO) :", meta["url"])
print("\nOK : binaire dans MinIO, reference dans PostgreSQL, zero BLOB en base.")
