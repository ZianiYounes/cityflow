import 'package:flutter/foundation.dart';
import 'models.dart';

/// Trajet en cours cote client (le backend a deja cree le trajet via la Saga).
class ActiveTrip {
  final Vehicle vehicle;
  final DateTime start;
  final int tripId;
  ActiveTrip(this.vehicle, this.start, this.tripId);
}

/// Tarification simple.
class Pricing {
  static const double unlock = 1.00; // frais de deblocage
  static const double perMinute = 0.20;

  static double cost(Duration d) {
    final minutes = d.inSeconds / 60.0;
    return unlock + minutes * perMinute;
  }
}

/// Etat global tres simple (singleton + ValueNotifier).
class AppState {
  AppState._();
  static final AppState i = AppState._();

  final ValueNotifier<ActiveTrip?> active = ValueNotifier(null);
  final ValueNotifier<double> wallet = ValueNotifier(24.50);

  void startTrip(Vehicle v, int tripId) {
    active.value = ActiveTrip(v, DateTime.now(), tripId);
  }

  /// Calcul local (utilise seulement en secours si le serveur ne repond pas).
  double endTrip() {
    final a = active.value;
    if (a == null) return 0;
    final price = Pricing.cost(DateTime.now().difference(a.start));
    wallet.value = (wallet.value - price);
    active.value = null;
    return price;
  }

  /// Cloture le trajet avec le montant renvoye par le serveur (prix officiel).
  void settleTrip(double price) {
    wallet.value = wallet.value - price;
    active.value = null;
  }
}
