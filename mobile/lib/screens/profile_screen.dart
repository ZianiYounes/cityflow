import 'package:flutter/material.dart';
import '../api.dart';
import '../models.dart';
import '../theme.dart';
import '../widgets.dart';
import 'login_screen.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});
  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  Map<String, dynamic>? _me;
  List<Trip> _trips = [];

  @override
  void initState() {
    super.initState();
    Api.instance.me().then((m) {
      if (mounted) setState(() => _me = m);
    }).catchError((_) {});
    Api.instance.myTrips().then((t) {
      if (mounted) setState(() => _trips = t);
    }).catchError((_) {});
  }

  int get _done => _trips.where((t) => t.status != 'cancelled').length;
  double get _co2 => _done * 0.18;

  Future<void> _logout() async {
    await Api.instance.logout();
    if (!mounted) return;
    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => const LoginScreen()),
      (r) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    final email = _me?['email'] as String? ?? '...';
    final roles = (_me?['roles'] as List?)?.cast<String>() ?? [];
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          GradientHeader(
            title: 'Profil',
            bottom: Row(children: [
              CircleAvatar(
                radius: 32,
                backgroundColor: Colors.white,
                child: Text(
                  email.isNotEmpty ? email[0].toUpperCase() : 'U',
                  style: const TextStyle(color: kBrand, fontSize: 28, fontWeight: FontWeight.w800),
                ),
              ),
              const SizedBox(width: 16),
              Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(email, style: const TextStyle(color: Colors.white, fontSize: 17, fontWeight: FontWeight.w700)),
                const SizedBox(height: 2),
                Text(roles.isEmpty ? 'Usager' : roles.join(', '),
                    style: TextStyle(color: Colors.white.withOpacity(0.88))),
              ])),
            ]),
          ),
          const SizedBox(height: 18),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Row(children: [
              Expanded(child: StatTile(icon: Icons.route, value: '$_done', label: 'Trajets', color: kBrand)),
              const SizedBox(width: 12),
              Expanded(child: StatTile(icon: Icons.eco, value: '${_co2.toStringAsFixed(1)} kg', label: 'CO2 evite', color: kEco)),
              const SizedBox(width: 12),
              Expanded(child: StatTile(icon: Icons.star, value: '4.9', label: 'Note', color: kWarn)),
            ]),
          ),
          const SizedBox(height: 22),
          _section('Compte'),
          _tile(Icons.person_outline, 'Informations personnelles'),
          _tile(Icons.credit_card, 'Moyens de paiement'),
          _tile(Icons.notifications_none, 'Notifications'),
          const SizedBox(height: 14),
          _section('Application'),
          _tile(Icons.shield_outlined, 'Confidentialite et securite'),
          _tile(Icons.help_outline, 'Aide et support'),
          _tile(Icons.info_outline, 'A propos de CityFlow'),
          const SizedBox(height: 18),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: OutlinedButton.icon(
              style: OutlinedButton.styleFrom(
                minimumSize: const Size.fromHeight(52),
                foregroundColor: kDanger,
                side: const BorderSide(color: Color(0xFFF1D5D9)),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
              ),
              icon: const Icon(Icons.logout),
              label: const Text('Se deconnecter'),
              onPressed: _logout,
            ),
          ),
          const SizedBox(height: 24),
          const Center(child: Text('CityFlow v1.0.0', style: TextStyle(color: kMuted, fontSize: 12))),
          const SizedBox(height: 24),
        ],
      ),
    );
  }

  Widget _section(String t) => Padding(
        padding: const EdgeInsets.fromLTRB(20, 4, 20, 8),
        child: Text(t, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w800, color: kMuted)),
      );

  Widget _tile(IconData icon, String title) => Container(
        margin: const EdgeInsets.fromLTRB(16, 0, 16, 8),
        decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(16), boxShadow: [softShadow]),
        child: ListTile(
          leading: Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(color: kBrand.withOpacity(0.10), borderRadius: BorderRadius.circular(10)),
            child: Icon(icon, color: kBrand, size: 20),
          ),
          title: Text(title, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14.5)),
          trailing: const Icon(Icons.chevron_right, color: kMuted),
          onTap: () {},
        ),
      );
}
