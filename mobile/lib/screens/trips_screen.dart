import 'package:flutter/material.dart';
import '../api.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';

class TripsScreen extends StatefulWidget {
  const TripsScreen({super.key});
  @override
  State<TripsScreen> createState() => _TripsScreenState();
}

class _TripsScreenState extends State<TripsScreen> {
  List<Trip> _trips = [];
  bool _loading = true;
  String? _error;

  static const _labels = {
    'ongoing': 'En cours', 'finished': 'Termine',
    'reserved': 'Reserve', 'cancelled': 'Annule',
  };

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() { _loading = true; _error = null; });
    try {
      final t = await Api.instance.myTrips();
      setState(() { _trips = t; _loading = false; });
    } catch (e) {
      setState(() { _error = 'Trajets injoignables.'; _loading = false; });
    }
  }

  double get _spent => _trips
      .where((t) => t.status != 'cancelled')
      .fold(0.0, (s, t) => s + (t.priceCents ?? 0) / 100);
  int get _done => _trips.where((t) => t.status != 'cancelled').length;
  double get _co2 => _done * 0.18; // kg economises (estimation)

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          GradientHeader(
            title: 'Mes trajets',
            subtitle: 'Ton historique CityFlow',
            trailing: IconButton(onPressed: _load, icon: const Icon(Icons.refresh, color: Colors.white)),
            bottom: Row(children: [
              Expanded(child: _headStat('$_done', 'trajets')),
              _divider(),
              Expanded(child: _headStat('${_spent.toStringAsFixed(2)} E', 'depenses')),
              _divider(),
              Expanded(child: _headStat('${_co2.toStringAsFixed(1)} kg', 'CO2 evite')),
            ]),
          ),
          const SizedBox(height: 16),
          if (_loading)
            const Padding(padding: EdgeInsets.all(40), child: Center(child: CircularProgressIndicator()))
          else if (_error != null)
            Padding(padding: const EdgeInsets.all(24), child: Center(child: Text(_error!)))
          else if (_trips.isEmpty)
            const Padding(padding: EdgeInsets.all(40), child: Center(child: Text('Aucun trajet pour l\'instant.')))
          else
            ..._trips.map(_tripCard),
          const SizedBox(height: 20),
        ],
      ),
    );
  }

  Widget _headStat(String v, String l) => Column(children: [
        Text(v, style: const TextStyle(color: Colors.white, fontSize: 20, fontWeight: FontWeight.w800)),
        Text(l, style: TextStyle(color: Colors.white.withOpacity(0.85), fontSize: 12)),
      ]);

  Widget _divider() => Container(width: 1, height: 34, color: Colors.white24);

  Widget _tripCard(Trip t) {
    final price = t.priceCents != null ? '${(t.priceCents! / 100).toStringAsFixed(2)} EUR' : '-';
    final c = statusColor(t.status);
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 0, 16, 12),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(18), boxShadow: [softShadow]),
      child: Row(children: [
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(color: c.withOpacity(0.12), borderRadius: BorderRadius.circular(14)),
          child: Icon(Icons.pedal_bike, color: c),
        ),
        const SizedBox(width: 14),
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('Trajet #${t.id}', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15)),
          const SizedBox(height: 2),
          Text('Vehicule ${t.vehicleId ?? "-"} - borne ${t.stationId ?? "-"}',
              style: const TextStyle(color: kMuted, fontSize: 12.5)),
        ])),
        Column(crossAxisAlignment: CrossAxisAlignment.end, children: [
          Text(price, style: const TextStyle(fontWeight: FontWeight.w800)),
          const SizedBox(height: 4),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
            decoration: BoxDecoration(color: c.withOpacity(0.12), borderRadius: BorderRadius.circular(20)),
            child: Text(_labels[t.status] ?? t.status,
                style: TextStyle(color: c, fontWeight: FontWeight.w600, fontSize: 11.5)),
          ),
        ]),
      ]),
    );
  }
}
