import 'package:flutter/material.dart';

const kBrand = Color(0xFF5B4CF0);
const kBrand2 = Color(0xFF8B5CF6);
const kInk = Color(0xFF151321);
const kBg = Color(0xFFF4F3FA);
const kCard = Colors.white;
const kEco = Color(0xFF15A66A);
const kWarn = Color(0xFFC9820A);
const kDanger = Color(0xFFE23B4E);
const kMuted = Color(0xFF8A8796);

const brandGradient = LinearGradient(
  colors: [kBrand, kBrand2],
  begin: Alignment.topLeft,
  end: Alignment.bottomRight,
);

ThemeData buildTheme() {
  final scheme = ColorScheme.fromSeed(seedColor: kBrand, primary: kBrand);
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: kBg,
    fontFamily: 'Roboto',
    appBarTheme: const AppBarTheme(
      backgroundColor: Colors.transparent,
      foregroundColor: kInk,
      elevation: 0,
      centerTitle: false,
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: kBrand,
        foregroundColor: Colors.white,
        minimumSize: const Size.fromHeight(54),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
      ),
    ),
    cardTheme: CardThemeData(
      color: kCard,
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: Colors.white,
      indicatorColor: kBrand.withOpacity(0.12),
      labelTextStyle: WidgetStateProperty.all(
        const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
      ),
    ),
  );
}

Color statusColor(String s) {
  switch (s) {
    case 'available':
      return kEco;
    case 'in_use':
    case 'ongoing':
      return kBrand;
    case 'low_battery':
      return kWarn;
    case 'fault':
    case 'cancelled':
      return kDanger;
    default:
      return kMuted;
  }
}

BoxShadow get softShadow => BoxShadow(
      color: Colors.black.withOpacity(0.06),
      blurRadius: 20,
      offset: const Offset(0, 8),
    );

IconData vehicleIcon(String type) {
  switch (type) {
    case 'car':
      return Icons.directions_car_filled;
    case 'scooter':
      return Icons.electric_scooter;
    default:
      return Icons.pedal_bike;
  }
}

String vehicleLabel(String type) {
  switch (type) {
    case 'car':
      return 'Voiture';
    case 'scooter':
      return 'Trottinette';
    default:
      return 'Velo';
  }
}
