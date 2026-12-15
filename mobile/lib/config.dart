/// Configuration reseau de l'app CityFlow.
///
/// IMPORTANT : un telephone ne connait pas "localhost" du PC.
///  - Emulateur Android  -> host = 10.0.2.2 (alias du localhost du PC)
///  - Vrai telephone     -> host = l'IP LAN de ton PC (ex. 192.168.1.20),
///                          PC et telephone sur le meme Wi-Fi.
///  - iOS simulateur      -> host = 127.0.0.1
class Config {
  // Vrai telephone : l'IP LAN du PC (verifie avec ipconfig -> Adresse IPv4).
  // Web (Chrome)/Windows desktop : "localhost".  Emulateur Android : "10.0.2.2".
  static const String host = "192.168.1.4";

  static const Map<String, int> ports = {
    "auth": 8000,
    "trips": 8002,
    "stations": 8004,
    "fleet": 8005,
    "ai": 8006,
  };

  static String base(String service) => "http://$host:${ports[service]}";
}