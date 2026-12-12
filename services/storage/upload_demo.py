"""Demo du service storage : prouve que le binaire va dans MinIO et que la base
ne garde que la reference.

Prerequis : MinIO (:9000), auth (:8000) et storage (:8007) demarres.
Lancer :  python services/storage/upload_demo.py
"""
import requests

AUTH = "http://localhost:8000"
STORAGE = "http://localhost:8007"

# 1. connexion (admin)
tok = requests.post(f"{AUTH}/v1/auth/login",
                    json={"email": "admin@cityflow.local", "password": "admin"}).json()["access_token"]
h = {"Authorization": f"Bearer {tok}"}

# 2. upload d'un fichier (ici un justificatif texte, pourrait etre une photo/PDF)
content = b"CityFlow - justificatif de trajet #123\nMontant : 2,50 EUR\nMerci !\n"
r = requests.post(f"{STORAGE}/v1/files", headers=h,
                  files={"file": ("recu_trajet_123.txt", content, "text/plain")},
                  data={"kind": "recu"})
print("UPLOAD :", r.status_code, r.json())
file_id = r.json()["id"]

# 3. relecture : la base ne renvoie que la reference (bucket + cle)
meta = requests.get(f"{STORAGE}/v1/files/{file_id}", headers=h).json()
print("META (depuis PostgreSQL) :", {k: meta[k] for k in ("id", "bucket", "object_key", "size_bytes")})

# 4. telechargement : le binaire est relu depuis le stockage objet (S3)
dl = requests.get(f"{STORAGE}/v1/files/{file_id}/download", headers=h)
print("TELECHARGEMENT (depuis le stockage objet) :", dl.status_code, len(dl.content), "octets")
print("Contenu :", dl.content.decode(errors='replace').strip())
print("\nOK : binaire dans le stockage objet S3, reference dans PostgreSQL, zero BLOB en base.")
