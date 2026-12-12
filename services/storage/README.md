# Service storage — stockage objet S3

Les fichiers (justificatifs, photos, exports, avatars...) sont stockes dans un
**stockage objet compatible S3**. PostgreSQL ne garde que la **reference**
(`bucket` + `object_key`) dans `media.files`. **Aucun binaire en base.**

Le code utilise le client S3 (`minio`), donc il marche avec n'importe quel
serveur S3 : MinIO, SeaweedFS, ou moto. On vise `localhost:9000`.

> Note : les binaires officiels de MinIO et son image Docker ont ete archives
> par l'editeur (indisponibles). On utilise donc un autre serveur S3, sans rien
> changer au code.

## Option A — moto (le plus rapide, pur Python, aucun telechargement externe)
```powershell
pip install "moto[server]"
moto_server -p 9000
```
Laisse la fenetre ouverte. C'est un serveur S3 local sur le port 9000.

## Option B — SeaweedFS (vrai stockage objet/fichiers distribue, pour la prod)
Telecharge `weed.exe` depuis les releases GitHub de SeaweedFS
(`github.com/seaweedfs/seaweedfs/releases`, zip windows amd64), puis :
```powershell
# config S3 avec les memes identifiants
'{ "identities":[{"name":"admin","credentials":[{"accessKey":"minioadmin","secretKey":"minioadmin"}],"actions":["Admin","Read","Write"]}] }' | Out-File -Encoding ascii s3config.json
.\weed.exe server -s3 -s3.port=9000 -s3.config=.\s3config.json -dir=C:\seaweed\data
```

## Puis, dans les deux cas
```powershell
# 1. schema media (dans pgAdmin) : storage\postgres\002_media.sql
# 2. lancer le service
cd services\storage
pip install -r requirements.txt
$env:PORT="8007" ; python app.py
# 3. demo complete
python services\storage\upload_demo.py
```

La demo affiche : upload -> stockage objet, reference -> PostgreSQL, puis
telechargement du binaire relu depuis le stockage objet.

## Endpoints
- `POST /v1/files` (multipart `file` + form `kind`) -> upload + metadonnees
- `GET  /v1/files` -> liste des metadonnees
- `GET  /v1/files/<id>` -> metadonnees (+ lien de telechargement)
- `GET  /v1/files/<id>/download` -> le binaire, relu depuis le stockage objet
