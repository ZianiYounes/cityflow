import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import '../api.dart';
import '../models.dart';
import '../state.dart';
import '../theme.dart';
import '../widgets.dart';
import 'active_trip_screen.dart';
import 'trips_screen.dart';
import 'wallet_screen.dart';
import 'profile_screen.dart';
import 'scan_screen.dart';
import 'chat_screen.dart';
import 'notifications_screen.dart';
import 'package:geolocator/geolocator.dart';

final _dist = const Distance();

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _index = 0;

  @override
  Widget build(BuildContext context) {
    final pages = const [ExploreTab(), TripsScreen(), ChatScreen(), WalletScreen(), ProfileScreen()];
    return Scaffold(
      body: pages[_index],
      floatingActionButton: _index == 0
          ? FloatingActionButton.extended(
              onPressed: () => Navigator.push(
                  context, MaterialPageRoute(builder: (_) => const ScanScreen())),
              backgroundColor: kBrand,
              icon: const Icon(Icons.contactless, color: Colors.white),
              label: const Text('Scanner', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w700)),
            )
          : null,
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.explore_outlined), selectedIcon: Icon(Icons.explore), label: 'Explorer'),
          NavigationDestination(icon: Icon(Icons.route_outlined), selectedIcon: Icon(Icons.route), label: 'Trajets'),
          NavigationDestination(icon: Icon(Icons.smart_toy_outlined), selectedIcon: Icon(Icons.smart_toy), label: 'Assistant'),
          NavigationDestination(icon: Icon(Icons.account_balance_wallet_outlined), selectedIcon: Icon(Icons.account_balance_wallet), label: 'Portefeuille'),
          NavigationDestination(icon: Icon(Icons.person_outline), selectedIcon: Icon(Icons.person), label: 'Profil'),
        ],
      ),
    );
  }
}

// ----------------------------- Explorer -----------------------------
class ExploreTab extends StatefulWidget {
  const ExploreTab({super.key});
  @override
  State<ExploreTab> createState() => _ExploreTabState();
}

class _ExploreTabState extends State<ExploreTab> {
  List<Vehicle> _vehicles = [];
  List<Station> _stations = [];
  bool _loading = true;
  String? _error;
  String _filter = '';

  // Position de l'utilisateur (defaut : centre de Paris tant que le GPS n'a pas repondu).
  LatLng _me = const LatLng(48.8566, 2.3522);
  final MapController _mapCtrl = MapController();

  @override
  void initState() {
    super.initState();
    _load();
    _locate();
  }

  /// Recupere la vraie position GPS (avec demande de permission) et recentre la carte.
  Future<void> _locate() async {
    try {
      if (!await Geolocator.isLocationServiceEnabled()) return;
      LocationPermission perm = await Geolocator.checkPermission();
      if (perm == LocationPermission.denied) {
        perm = await Geolocator.requestPermission();
      }
      if (perm == LocationPermission.denied || perm == LocationPermission.deniedForever) {
        return;
      }
      final pos = await Geolocator.getCurrentPosition();
      if (!mounted) return;
      setState(() {
        _me = LatLng(pos.latitude, pos.longitude);
        _vehicles.sort((a, b) => _distOf(a).compareTo(_distOf(b)));
      });
      _mapCtrl.move(_me, 15);
    } catch (_) {
      // GPS indisponible : on garde Paris par defaut, pas de blocage.
    }
  }

  Future<void> _load() async {
    setState(() { _loading = true; _error = null; });
    try {
      final v = await Api.instance.availableVehicles();
      final s = await Api.instance.stations();
      v.sort((a, b) => _distOf(a).compareTo(_distOf(b)));
      setState(() { _vehicles = v; _stations = s; _loading = false; });
    } catch (e) {
      setState(() { _error = 'Services injoignables. Verifie que le backend tourne.'; _loading = false; });
    }
  }

  double _distOf(Vehicle v) => _dist.as(LengthUnit.Meter, _me, LatLng(v.lat!, v.lng!));
  List<Vehicle> get _filtered => _filter.isEmpty ? _vehicles : _vehicles.where((v) => v.type == _filter).toList();

  Station? _nearestStation(double lat, double lng) {
    if (_stations.isEmpty) return null;
    Station best = _stations.first;
    double bd = double.infinity;
    for (final s in _stations) {
      final d = _dist.as(LengthUnit.Meter, LatLng(lat, lng), LatLng(s.lat, s.lng));
      if (d < bd) { bd = d; best = s; }
    }
    return best;
  }

  void _openVehicle(Vehicle v) {
    if (AppState.i.active.value != null) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        content: const Text('Tu as deja un trajet en cours.'),
        action: SnackBarAction(label: 'Voir', onPressed: () => Navigator.push(
            context, MaterialPageRoute(builder: (_) => const ActiveTripScreen()))),
      ));
      return;
    }
    final station = _nearestStation(v.lat!, v.lng!);
    final meters = _distOf(v).round();
    showModalBottomSheet(
      context: context, showDragHandle: true,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(28))),
      builder: (_) => Padding(
        padding: const EdgeInsets.fromLTRB(22, 4, 22, 28),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Container(padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(gradient: brandGradient, borderRadius: BorderRadius.circular(16)),
                child: Icon(vehicleIcon(v.type), color: Colors.white, size: 26)),
            const SizedBox(width: 14),
            Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(v.code, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
              Text('${vehicleLabel(v.type)} - a $meters m', style: const TextStyle(color: kMuted)),
            ])),
            const Chip(label: Text('Dispo'), backgroundColor: Color(0xFFE4F4E9),
                labelStyle: TextStyle(color: kEco, fontWeight: FontWeight.w700)),
          ]),
          const SizedBox(height: 16),
          BatteryBar(v.batteryPct),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(color: const Color(0xFFF4F3FA), borderRadius: BorderRadius.circular(14)),
            child: Row(children: const [
              Icon(Icons.info_outline, size: 18, color: kBrand), SizedBox(width: 8),
              Expanded(child: Text('Deblocage 1,00 EUR, puis 0,20 EUR / min', style: TextStyle(fontSize: 13))),
            ]),
          ),
          const SizedBox(height: 18),
          FilledButton.icon(
            icon: const Icon(Icons.lock_open),
            label: const Text('Debloquer et demarrer'),
            onPressed: () { Navigator.pop(context); _startTrip(v, station); },
          ),
        ]),
      ),
    );
  }

  Future<void> _startTrip(Vehicle v, Station? station) async {
    showDialog(context: context, barrierDismissible: false, builder: (_) => const Center(child: CircularProgressIndicator()));
    try {
      final res = await Api.instance.startTrip(v.vehicleId, station?.id ?? 1);
      if (!mounted) return;
      Navigator.pop(context);
      if (res['status'] == 'ongoing') {
        AppState.i.startTrip(v, res['trip_id'] as int);
        Navigator.push(context, MaterialPageRoute(builder: (_) => const ActiveTripScreen()));
        _load();
      } else {
        showDialog(context: context, builder: (_) => AlertDialog(
          icon: const Icon(Icons.cancel, color: kDanger, size: 46),
          title: const Text('Paiement refuse'),
          content: const Text('Le vehicule a ete libere automatiquement (Saga).'),
          actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('OK'))]));
      }
    } catch (e) {
      if (!mounted) return;
      Navigator.pop(context);
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Echec : service injoignable.')));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Stack(children: [
      Positioned.fill(
        child: _loading
            ? const Center(child: CircularProgressIndicator())
            : _error != null
                ? Center(child: Padding(padding: const EdgeInsets.all(24), child: Text(_error!, textAlign: TextAlign.center)))
                : FlutterMap(
                    mapController: _mapCtrl,
                    options: MapOptions(initialCenter: _me, initialZoom: 13.5),
                    children: [
                      TileLayer(urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png', userAgentPackageName: 'com.cityflow.mobile'),
                      MarkerLayer(markers: [
                        for (final s in _stations)
                          Marker(point: LatLng(s.lat, s.lng), width: 12, height: 12, child: Container(
                            decoration: BoxDecoration(color: const Color(0xFF151321), shape: BoxShape.circle,
                                border: Border.all(color: Colors.white, width: 1.5)))),
                        for (final v in _filtered)
                          Marker(point: LatLng(v.lat!, v.lng!), width: 38, height: 38, child: GestureDetector(
                            onTap: () => _openVehicle(v),
                            child: Container(
                              decoration: BoxDecoration(color: kEco, shape: BoxShape.circle,
                                  border: Border.all(color: Colors.white, width: 2.5), boxShadow: [softShadow]),
                              child: Icon(vehicleIcon(v.type), color: Colors.white, size: 19)))),
                        // Ma position : dessinee EN DERNIER (au-dessus de tout), avec halo.
                        Marker(point: _me, width: 54, height: 54, child: Stack(
                          alignment: Alignment.center, children: [
                            Container(decoration: BoxDecoration(
                                color: const Color(0x332F6BFF), shape: BoxShape.circle)),
                            Container(width: 20, height: 20, decoration: BoxDecoration(
                                color: const Color(0xFF2F6BFF), shape: BoxShape.circle,
                                border: Border.all(color: Colors.white, width: 3),
                                boxShadow: [softShadow])),
                          ])),
                      ]),
                    ],
                  ),
      ),
      Positioned(top: 0, left: 0, right: 0, child: _header()),
      Positioned(right: 14, top: 104, child: Material(
        color: Colors.white, shape: const CircleBorder(), elevation: 3,
        child: InkWell(customBorder: const CircleBorder(), onTap: _locate,
          child: const Padding(padding: EdgeInsets.all(10),
            child: Icon(Icons.my_location, color: kBrand, size: 22))))),
      ValueListenableBuilder<ActiveTrip?>(
        valueListenable: AppState.i.active,
        builder: (_, a, __) => a == null ? const SizedBox.shrink() : Positioned(
          left: 16, right: 16, bottom: 86, child: _activeBanner(a)),
      ),
      if (!_loading && _error == null) _sheet(),
    ]);
  }

  Widget _header() {
    return Container(
      padding: EdgeInsets.fromLTRB(20, MediaQuery.of(context).padding.top + 14, 12, 26),
      decoration: const BoxDecoration(gradient: brandGradient, borderRadius: BorderRadius.vertical(bottom: Radius.circular(26))),
      child: Row(children: [
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          const Text('Autour de toi', style: TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w800)),
          Text('${_filtered.length} vehicules disponibles', style: TextStyle(color: Colors.white.withOpacity(0.88), fontSize: 13)),
        ])),
        IconButton(onPressed: _load, icon: const Icon(Icons.refresh, color: Colors.white)),
        IconButton(
          onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const NotificationsScreen())),
          icon: const Icon(Icons.notifications_none, color: Colors.white)),
      ]),
    );
  }

  Widget _activeBanner(ActiveTrip a) {
    return GestureDetector(
      onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const ActiveTripScreen())),
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(gradient: brandGradient, borderRadius: BorderRadius.circular(18), boxShadow: [softShadow]),
        child: Row(children: [
          const Icon(Icons.timer, color: Colors.white),
          const SizedBox(width: 12),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text('Trajet en cours - ${a.vehicle.code}', style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w700)),
            const Text('Appuie pour voir le detail', style: TextStyle(color: Colors.white70, fontSize: 12)),
          ])),
          const Icon(Icons.chevron_right, color: Colors.white),
        ]),
      ),
    );
  }

  Widget _sheet() {
    return DraggableScrollableSheet(
      initialChildSize: 0.26, minChildSize: 0.14, maxChildSize: 0.82,
      builder: (_, controller) => Container(
        decoration: BoxDecoration(color: Colors.white,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(26)), boxShadow: [softShadow]),
        child: ListView(
          controller: controller,
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 20),
          children: [
            Center(child: Container(width: 44, height: 5, decoration: BoxDecoration(
                color: const Color(0xFFE0DEEA), borderRadius: BorderRadius.circular(4)))),
            const SizedBox(height: 14),
            SizedBox(height: 38, child: ListView(scrollDirection: Axis.horizontal, children: [
              Pill(label: 'Tous', selected: _filter == '', onTap: () => setState(() => _filter = '')),
              const SizedBox(width: 8),
              Pill(label: 'Velos', icon: Icons.pedal_bike, selected: _filter == 'bike', onTap: () => setState(() => _filter = 'bike')),
              const SizedBox(width: 8),
              Pill(label: 'Trottinettes', icon: Icons.electric_scooter, selected: _filter == 'scooter', onTap: () => setState(() => _filter = 'scooter')),
              const SizedBox(width: 8),
              Pill(label: 'Voitures', icon: Icons.directions_car_filled, selected: _filter == 'car', onTap: () => setState(() => _filter = 'car')),
            ])),
            const SizedBox(height: 14),
            ..._filtered.take(30).map((v) => _vehicleRow(v)),
          ],
        ),
      ),
    );
  }

  Widget _vehicleRow(Vehicle v) {
    final meters = _distOf(v).round();
    return InkWell(
      onTap: () => _openVehicle(v),
      borderRadius: BorderRadius.circular(16),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 8),
        child: Row(children: [
          Container(padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(color: kBrand.withOpacity(0.10), borderRadius: BorderRadius.circular(14)),
              child: Icon(vehicleIcon(v.type), color: kBrand)),
          const SizedBox(width: 12),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(v.code, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15)),
            const SizedBox(height: 4),
            BatteryBar(v.batteryPct),
          ])),
          Column(crossAxisAlignment: CrossAxisAlignment.end, children: [
            Text('$meters m', style: const TextStyle(fontWeight: FontWeight.w700)),
            const Text('a pied', style: TextStyle(color: kMuted, fontSize: 11.5)),
          ]),
          const SizedBox(width: 6),
          const Icon(Icons.chevron_right, color: kMuted),
        ]),
      ),
    );
  }
}
