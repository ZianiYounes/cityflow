/// Configuration reseau de l'app CityFlow.
///
/// Vrai telephone -> host = l'IP LAN du PC (ipconfig -> Adresse IPv4 Wi-Fi).
/// Quand tu changes de Wi-Fi, mets a jour `host` ci-dessous.
class Config {
  static const String host = "10.3.206.241";

  static const Map<String, int> ports = {
    "auth": 8000,
    "trips": 8002,
    "stations": 8004,
    "fleet": 8005,
    "ai": 8006,
  };

  static String base(String service) => "http://$host:${ports[service]}";
}