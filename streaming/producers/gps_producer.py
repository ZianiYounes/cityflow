# Producer Kafka -- positions GPS des vehicules
# TODO -- a ecrire a la main :
#   - KafkaProducer (bootstrap localhost:9092), serializer JSON
#   - boucle : generer des positions GPS (vehicle_id, lat, lon, battery) et envoyer sur le topic 'gps'
