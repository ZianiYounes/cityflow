import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'config.dart';
import 'models.dart';

/// Client API CityFlow (singleton simple). Gere le jeton JWT et les appels REST.
class Api {
  Api._();
  static final Api instance = Api._();

  String? _token;

  Map<String, String> get _headers => {
        'Content-Type': 'application/json',
        if (_token != null) 'Authorization': 'Bearer $_token',
      };

  bool get isLoggedIn => _token != null;

  Future<void> loadToken() async {
    final sp = await SharedPreferences.getInstance();
    _token = sp.getString('cf_token');
  }

  Future<void> _saveToken(String? t) async {
    _token = t;
    final sp = await SharedPreferences.getInstance();
    if (t == null) {
      await sp.remove('cf_token');
    } else {
      await sp.setString('cf_token', t);
    }
  }

  Future<void> logout() => _saveToken(null);

  Future<void> login(String email, String password) async {
    final r = await http.post(
      Uri.parse('${Config.base("auth")}/v1/auth/login'),
      headers: _headers,
      body: jsonEncode({'email': email, 'password': password}),
    );
    if (r.statusCode != 200) {
      throw Exception('Identifiants invalides');
    }
    await _saveToken(jsonDecode(r.body)['access_token'] as String);
  }

  Future<Map<String, dynamic>> me() async {
    final r = await http.get(Uri.parse('${Config.base("auth")}/v1/auth/me'),
        headers: _headers);
    if (r.statusCode != 200) throw Exception('Session expiree');
    return jsonDecode(r.body) as Map<String, dynamic>;
  }

  Future<List<Vehicle>> availableVehicles() async {
    final r = await http.get(
      Uri.parse('${Config.base("fleet")}/v1/fleet?status=available&limit=80'),
      headers: _headers,
    );
    if (r.statusCode != 200) throw Exception('Flotte injoignable');
    final data = jsonDecode(r.body);
    final items = (data is Map) ? data['items'] : data;
    return (items as List)
        .map((e) => Vehicle.fromJson(e as Map<String, dynamic>))
        .where((v) => v.lat != null && v.lng != null)
        .toList();
  }

  Future<List<Station>> stations() async {
    final r = await http.get(
        Uri.parse('${Config.base("stations")}/v1/stations'),
        headers: _headers);
    if (r.statusCode != 200) throw Exception('Bornes injoignables');
    return (jsonDecode(r.body) as List)
        .map((e) => Station.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  /// Demarre un trajet : la Saga cote serveur reserve le vehicule puis encaisse
  /// le deblocage. Renvoie {status, trip_id} : status "ongoing" si ok,
  /// "cancelled" si le paiement est refuse (le vehicule est libere par la Saga).
  Future<Map<String, dynamic>> startTrip(int vehicleId, int stationId,
      {int amountCents = 100}) async {
    final r = await http.post(
      Uri.parse('${Config.base("trips")}/v1/trips'),
      headers: _headers,
      body: jsonEncode({
        'vehicle_id': vehicleId,
        'start_station_id': stationId,
        'amount_cents': amountCents,
      }),
    );
    final body = jsonDecode(r.body) as Map<String, dynamic>;
    if (r.statusCode == 201) {
      return {'status': body['status'] ?? 'ongoing', 'trip_id': body['trip_id'] ?? 0};
    }
    if (r.statusCode == 402) {
      return {'status': 'cancelled', 'trip_id': body['trip_id'] ?? 0};
    }
    throw Exception(body['error'] ?? 'Echec du trajet');
  }

  /// Termine un trajet cote serveur : libere le vehicule, calcule le prix final
  /// (deblocage + duree) et encaisse le solde. Renvoie {price_cents, minutes}.
  Future<Map<String, dynamic>> endTrip(int tripId) async {
    final r = await http.post(
      Uri.parse('${Config.base("trips")}/v1/trips/$tripId/end'),
      headers: _headers,
    );
    if (r.statusCode != 200) {
      throw Exception('Fin de trajet impossible');
    }
    return jsonDecode(r.body) as Map<String, dynamic>;
  }

  /// Chatbot : envoie un message a l'assistant (service ai) et renvoie sa reponse.
  Future<String> aiChat(String message) async {
    final r = await http.post(
      Uri.parse('${Config.base("ai")}/v1/ai/chat'),
      headers: _headers,
      body: jsonEncode({'message': message}),
    );
    if (r.statusCode != 200) throw Exception('Assistant injoignable');
    return (jsonDecode(r.body) as Map<String, dynamic>)['reply'] as String? ?? '';
  }

  Future<List<Trip>> myTrips() async {
    final r = await http.get(
        Uri.parse('${Config.base("trips")}/v1/trips?limit=50'),
        headers: _headers);
    if (r.statusCode != 200) throw Exception('Trajets injoignables');
    return (jsonDecode(r.body) as List)
        .map((e) => Trip.fromJson(e as Map<String, dynamic>))
        .toList();
  }
}
