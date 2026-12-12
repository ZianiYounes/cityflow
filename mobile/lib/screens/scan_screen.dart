import 'dart:async';
import 'package:flutter/material.dart';
import '../api.dart';
import '../models.dart';
import '../state.dart';
import '../theme.dart';
import 'active_trip_screen.dart';

/// Deblocage sans contact (badge NFC) ou QR code.
/// Sur mobile reel, on brancherait le plugin `nfc_manager` / `mobile_scanner`.
/// Ici l'etape materielle est simulee pour tourner partout (web, emulateur).
class ScanScreen extends StatefulWidget {
  const ScanScreen({super.key});
  @override
  State<ScanScreen> createState() => _ScanScreenState();
}

class _ScanScreenState extends State<ScanScreen> with SingleTickerProviderStateMixin {
  late final AnimationController _c;
  List<Vehicle> _vehicles = [];
  bool _scanning = false;
  Vehicle? _detected;

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: const Duration(seconds: 2))..repeat();
    Api.instance.availableVehicles().then((v) {
      if (mounted) setState(() => _vehicles = v);
    }).catchError((_) {});
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  Future<void> _scan({required String mode}) async {
    if (AppState.i.active.value != null) {
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Tu as deja un trajet en cours.')));
      return;
    }
    if (_vehicles.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Aucun vehicule disponible a proximite.')));
      return;
    }
    setState(() => _scanning = true);
    // Simulation de la lecture du badge / QR
    await Future.delayed(const Duration(milliseconds: 1600));
    final v = _vehicles.first;
    setState(() => _detected = v);
    await Future.delayed(const Duration(milliseconds: 700));

    try {
      final res = await Api.instance.startTrip(v.vehicleId, 1);
      if (!mounted) return;
      if (res['status'] == 'ongoing') {
        AppState.i.startTrip(v, res['trip_id'] as int);
        Navigator.pushReplacement(context,
            MaterialPageRoute(builder: (_) => const ActiveTripScreen()));
      } else {
        setState(() { _scanning = false; _detected = null; });
        _dialog('Paiement refuse', 'Le vehicule a ete libere (Saga).');
      }
    } catch (e) {
      if (!mounted) return;
      setState(() { _scanning = false; _detected = null; });
      _dialog('Erreur', 'Service injoignable.');
    }
  }

  void _dialog(String t, String m) => showDialog(
        context: context,
        builder: (_) => AlertDialog(
          title: Text(t),
          content: Text(m),
          actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('OK'))],
        ),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(gradient: brandGradient),
        child: SafeArea(
          child: Column(
            children: [
              Align(
                alignment: Alignment.centerLeft,
                child: IconButton(
                  icon: const Icon(Icons.close, color: Colors.white),
                  onPressed: () => Navigator.pop(context),
                ),
              ),
              const Spacer(),
              Text(_scanning ? 'Lecture du badge...' : 'Debloquer sans contact',
                  style: const TextStyle(color: Colors.white, fontSize: 24, fontWeight: FontWeight.w800)),
              const SizedBox(height: 8),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 40),
                child: Text(
                  _detected != null
                      ? 'Vehicule detecte : ${_detected!.code}'
                      : 'Approche ton telephone du badge NFC du vehicule, ou scanne son QR code.',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: Colors.white.withOpacity(0.9), fontSize: 14.5),
                ),
              ),
              const Spacer(),
              // Cercle NFC avec anneaux pulsants
              SizedBox(
                height: 240,
                width: 240,
                child: AnimatedBuilder(
                  animation: _c,
                  builder: (_, __) => Stack(
                    alignment: Alignment.center,
                    children: [
                      _ring(_c.value),
                      _ring((_c.value + 0.5) % 1.0),
                      Container(
                        height: 120, width: 120,
                        decoration: BoxDecoration(
                          color: Colors.white,
                          shape: BoxShape.circle,
                          boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.2), blurRadius: 24)],
                        ),
                        child: Icon(
                          _detected != null ? Icons.check_circle : Icons.contactless,
                          color: _detected != null ? kEco : kBrand, size: 58,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const Spacer(),
              Padding(
                padding: const EdgeInsets.fromLTRB(24, 0, 24, 28),
                child: Column(
                  children: [
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        style: FilledButton.styleFrom(
                            backgroundColor: Colors.white, foregroundColor: kBrand),
                        icon: const Icon(Icons.nfc),
                        label: Text(_scanning ? 'Scan en cours...' : 'Simuler le badge NFC'),
                        onPressed: _scanning ? null : () => _scan(mode: 'nfc'),
                      ),
                    ),
                    const SizedBox(height: 12),
                    SizedBox(
                      width: double.infinity,
                      child: OutlinedButton.icon(
                        style: OutlinedButton.styleFrom(
                          foregroundColor: Colors.white,
                          side: const BorderSide(color: Colors.white54),
                          minimumSize: const Size.fromHeight(50),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                        ),
                        icon: const Icon(Icons.qr_code_scanner),
                        label: const Text('Scanner le QR code'),
                        onPressed: _scanning ? null : () => _scan(mode: 'qr'),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _ring(double t) {
    final size = 120 + t * 120;
    return Container(
      height: size, width: size,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        border: Border.all(color: Colors.white.withOpacity((1 - t) * 0.5), width: 2),
      ),
    );
  }
}
