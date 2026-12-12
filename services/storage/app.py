# Service STORAGE -- fichiers binaires sur S3 (moto/MinIO)
# TODO -- a ecrire a la main :
#   - app = Flask + CORS + /metrics ; client boto3 (endpoint S3, bucket cityflow-media)
#   - creer le bucket au demarrage
#   - POST /v1/files : uploader un fichier vers S3, enregistrer les metadonnees en base (PAS le binaire en base)
#   - GET /v1/files et GET /v1/files/<id> (url presignee), GET /health
