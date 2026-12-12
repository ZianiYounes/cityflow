import 'package:flutter/material.dart';
import '../state.dart';
import '../theme.dart';
import '../widgets.dart';

class WalletScreen extends StatelessWidget {
  const WalletScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          const GradientHeader(title: 'Portefeuille', subtitle: 'Ton solde et tes paiements'),
          const SizedBox(height: 18),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: _card(),
          ),
          const SizedBox(height: 18),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Row(children: [
              Expanded(child: FilledButton.icon(
                icon: const Icon(Icons.add),
                label: const Text('Recharger 10 EUR'),
                onPressed: () => AppState.i.wallet.value += 10,
              )),
              const SizedBox(width: 12),
              Expanded(child: OutlinedButton.icon(
                style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(54),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16))),
                icon: const Icon(Icons.credit_card),
                label: const Text('Carte'),
                onPressed: () {},
              )),
            ]),
          ),
          const SizedBox(height: 22),
          const Padding(padding: EdgeInsets.symmetric(horizontal: 20),
              child: Text('Transactions', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w800))),
          const SizedBox(height: 10),
          _tx(Icons.pedal_bike, 'Trajet velo BK-0042', '-2,40 EUR', 'Aujourd\'hui'),
          _tx(Icons.add_circle_outline, 'Rechargement', '+10,00 EUR', 'Hier', positive: true),
          _tx(Icons.electric_scooter, 'Trajet trottinette SC-0190', '-3,10 EUR', 'Lundi'),
          const SizedBox(height: 20),
        ],
      ),
    );
  }

  Widget _card() {
    return ValueListenableBuilder<double>(
      valueListenable: AppState.i.wallet,
      builder: (_, bal, __) => Container(
        height: 190,
        padding: const EdgeInsets.all(22),
        decoration: BoxDecoration(
          gradient: brandGradient,
          borderRadius: BorderRadius.circular(24),
          boxShadow: [softShadow],
        ),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: const [
            Text('CityFlow Pay', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w700, fontSize: 16)),
            Icon(Icons.contactless, color: Colors.white),
          ]),
          const Spacer(),
          Text('${bal.toStringAsFixed(2)} EUR',
              style: const TextStyle(color: Colors.white, fontSize: 34, fontWeight: FontWeight.w800)),
          Text('Solde disponible', style: TextStyle(color: Colors.white.withOpacity(0.85))),
          const Spacer(),
          Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: const [
            Text('**** **** **** 4242', style: TextStyle(color: Colors.white, letterSpacing: 2)),
            Text('VISA', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w800, fontStyle: FontStyle.italic)),
          ]),
        ]),
      ),
    );
  }

  Widget _tx(IconData icon, String title, String amount, String when, {bool positive = false}) {
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 0, 16, 10),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(16), boxShadow: [softShadow]),
      child: Row(children: [
        Container(padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(color: (positive ? kEco : kBrand).withOpacity(0.12), borderRadius: BorderRadius.circular(12)),
            child: Icon(icon, color: positive ? kEco : kBrand)),
        const SizedBox(width: 12),
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(title, style: const TextStyle(fontWeight: FontWeight.w600)),
          Text(when, style: const TextStyle(color: kMuted, fontSize: 12)),
        ])),
        Text(amount, style: TextStyle(fontWeight: FontWeight.w800, color: positive ? kEco : kInk)),
      ]),
    );
  }
}
