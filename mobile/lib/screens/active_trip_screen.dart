import 'dart:async';
import 'package:flutter/material.dart';
import '../api.dart';
import '../state.dart';
import '../theme.dart';

class ActiveTripScreen extends StatefulWidget {
  const ActiveTripScreen({super.key});
  @override
  State<ActiveTripScreen> createState() => _ActiveTripScreenState();
}

class _ActiveTripScreenState extends State<ActiveTripScreen> {
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _timer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted) setState(() {});
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  String _fmt(Duration d) {
    final m = d.inMinutes.toString().padLeft(2, '0');
    final s = (d.inSeconds % 60).toString().padLeft(2, '0');
    return '$m:$s';
  }

  bool _ending = false;

  Future<void> _end() async {
    final a = AppState.i.active.value;
    if (a == null) {
      Navigator.pop(context);
      return;
    }
    setState(() => _ending = true);
    final duration = DateTime.now().difference(a.start);

    // Appel serveur : libere le vehicule + calcule le prix officiel + encaisse.
    double price;
    try {
      if (a.tripId > 0) {
        final res = await Api.instance.endTrip(a.tripId);
        price = ((res['price_cents'] ?? 0) as num) / 100.0;
        AppState.i.settleTrip(price); // solde + fin du trajet
      } else {
        price = AppState.i.endTrip(); // secours local
      }
    } catch (_) {
      price = AppState.i.endTrip(); // secours si serveur injoignable
    }
    if (!mounted) return;
    setState(() => _ending = false);

    showModalBottomSheet(
      context: context,
      isDismissible: false,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(28))),
      builder: (_) => Padding(
        padding: const EdgeInsets.fromLTRB(24, 24, 24, 32),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(color: kEco.withOpacity(0.12), shape: BoxShape.circle),
            child: const Icon(Icons.check_circle, color: kEco, size: 48),
          ),
          const SizedBox(height: 16),
          const Text('Trajet termine', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w800)),
          const SizedBox(height: 4),
          Text('Merci d\'avoir roule avec CityFlow', style: TextStyle(color: kMuted)),
          const SizedBox(height: 22),
          _summaryRow('Vehicule', a.vehicle.code),
          _summaryRow('Duree', _fmt(duration)),
          _summaryRow('Montant', '${price.toStringAsFixed(2)} EUR', strong: true),
          const SizedBox(height: 22),
          SizedBox(width: double.infinity, child: FilledButton(
            onPressed: () { Navigator.pop(context); Navigator.pop(context); },
            child: const Text('Terminer'),
          )),
        ]),
      ),
    );
  }

  Widget _summaryRow(String k, String v, {bool strong = false}) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 7),
        child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
          Text(k, style: const TextStyle(color: kMuted)),
          Text(v, style: TextStyle(fontWeight: strong ? FontWeight.w800 : FontWeight.w600,
              fontSize: strong ? 18 : 15, color: strong ? kBrand : kInk)),
        ]),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: ValueListenableBuilder<ActiveTrip?>(
        valueListenable: AppState.i.active,
        builder: (_, a, __) {
          if (a == null) {
            return const Center(child: Text('Aucun trajet en cours'));
          }
          final elapsed = DateTime.now().difference(a.start);
          final cost = Pricing.cost(elapsed);
          return Column(children: [
            Container(
              width: double.infinity,
              padding: EdgeInsets.fromLTRB(24, MediaQuery.of(context).padding.top + 20, 24, 36),
              decoration: const BoxDecoration(
                  gradient: brandGradient,
                  borderRadius: BorderRadius.vertical(bottom: Radius.circular(32))),
              child: Column(children: [
                Row(children: [
                  IconButton(onPressed: () => Navigator.pop(context),
                      icon: const Icon(Icons.keyboard_arrow_down, color: Colors.white)),
                  const Spacer(),
                  const Text('Trajet en cours', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w700)),
                  const Spacer(),
                  const SizedBox(width: 48),
                ]),
                const SizedBox(height: 10),
                Container(
                  padding: const EdgeInsets.all(18),
                  decoration: BoxDecoration(color: Colors.white.withOpacity(0.16), borderRadius: BorderRadius.circular(20)),
                  child: Icon(vehicleIcon(a.vehicle.type), color: Colors.white, size: 46),
                ),
                const SizedBox(height: 12),
                Text(a.vehicle.code, style: const TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w800)),
                Text(vehicleLabel(a.vehicle.type), style: const TextStyle(color: Colors.white70)),
              ]),
            ),
            Expanded(
              child: Padding(
                padding: const EdgeInsets.all(22),
                child: Column(children: [
                  Row(children: [
                    Expanded(child: _metric(Icons.timer, _fmt(elapsed), 'Duree')),
                    const SizedBox(width: 14),
                    Expanded(child: _metric(Icons.euro, cost.toStringAsFixed(2), 'Cout actuel')),
                  ]),
                  const SizedBox(height: 14),
                  Row(children: [
                    Expanded(child: _metric(Icons.bolt, '${a.vehicle.batteryPct}%', 'Batterie')),
                    const SizedBox(width: 14),
                    Expanded(child: _metric(Icons.speed, '0,20 EUR', 'Par minute')),
                  ]),
                  const Spacer(),
                  SizedBox(width: double.infinity, child: FilledButton.icon(
                    style: FilledButton.styleFrom(backgroundColor: kDanger),
                    icon: _ending
                        ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                        : const Icon(Icons.stop_circle_outlined),
                    label: Text(_ending ? 'Cloture en cours...' : 'Terminer le trajet'),
                    onPressed: _ending ? null : _end,
                  )),
                ]),
              ),
            ),
          ]);
        },
      ),
    );
  }

  Widget _metric(IconData icon, String value, String label) => Container(
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(20), boxShadow: [softShadow]),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Icon(icon, color: kBrand),
          const SizedBox(height: 10),
          Text(value, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
          Text(label, style: const TextStyle(color: kMuted, fontSize: 12.5)),
        ]),
      );
}
