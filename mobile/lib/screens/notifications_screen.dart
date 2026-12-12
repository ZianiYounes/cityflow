import 'package:flutter/material.dart';
import '../theme.dart';
import '../widgets.dart';

class NotificationsScreen extends StatelessWidget {
  const NotificationsScreen({super.key});

  static const _items = [
    (Icons.local_offer, kBrand, 'Offre du week-end', '-30% sur tes 3 prochains trajets.', 'il y a 1 h'),
    (Icons.ev_station, kEco, 'Station rechargee', '12 velos de nouveau disponibles a Bastille.', 'il y a 3 h'),
    (Icons.warning_amber, kWarn, 'Zone en tension', 'Peu de vehicules vers Republique ce matin.', 'il y a 5 h'),
    (Icons.verified, kBrand, 'Trajet termine', 'Merci ! 0,4 kg de CO2 evites.', 'hier'),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          GradientHeader(
            title: 'Notifications',
            subtitle: 'Tes alertes et offres',
            trailing: IconButton(
              icon: const Icon(Icons.arrow_back, color: Colors.white),
              onPressed: () => Navigator.pop(context),
            ),
          ),
          const SizedBox(height: 14),
          ..._items.map((n) => Container(
                margin: const EdgeInsets.fromLTRB(16, 0, 16, 10),
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                    color: Colors.white, borderRadius: BorderRadius.circular(18), boxShadow: [softShadow]),
                child: Row(children: [
                  Container(
                    padding: const EdgeInsets.all(11),
                    decoration: BoxDecoration(color: n.$2.withOpacity(0.12), borderRadius: BorderRadius.circular(14)),
                    child: Icon(n.$1, color: n.$2),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(n.$3, style: const TextStyle(fontWeight: FontWeight.w700)),
                      const SizedBox(height: 2),
                      Text(n.$4, style: const TextStyle(color: kMuted, fontSize: 12.5)),
                    ]),
                  ),
                  const SizedBox(width: 8),
                  Text(n.$5, style: const TextStyle(color: kMuted, fontSize: 11)),
                ]),
              )),
          const SizedBox(height: 20),
        ],
      ),
    );
  }
}
