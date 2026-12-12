class Vehicle {
  final int vehicleId;
  final String type; // bike | scooter | car
  final String status;
  final int batteryPct;
  final double? lat;
  final double? lng;

  Vehicle({
    required this.vehicleId,
    required this.type,
    required this.status,
    required this.batteryPct,
    this.lat,
    this.lng,
  });

  factory Vehicle.fromJson(Map<String, dynamic> j) => Vehicle(
        vehicleId: j['vehicle_id'] ?? 0,
        type: j['type'] ?? 'bike',
        status: j['status'] ?? 'available',
        batteryPct: j['battery_pct'] ?? 0,
        lat: (j['lat'] as num?)?.toDouble(),
        lng: (j['lng'] as num?)?.toDouble(),
      );

  String get code {
    const p = {'bike': 'BK', 'scooter': 'SC', 'car': 'CR'};
    return '${p[type] ?? 'VH'}-${vehicleId.toString().padLeft(4, '0')}';
  }

  String get label {
    const l = {'bike': 'Velo', 'scooter': 'Trottinette', 'car': 'Voiture'};
    return l[type] ?? type;
  }
}

class Station {
  final int id;
  final String name;
  final double lat;
  final double lng;
  final int capacity;

  Station({
    required this.id,
    required this.name,
    required this.lat,
    required this.lng,
    required this.capacity,
  });

  factory Station.fromJson(Map<String, dynamic> j) => Station(
        id: j['id'] ?? 0,
        name: j['name'] ?? '',
        lat: (j['lat'] as num).toDouble(),
        lng: (j['lng'] as num).toDouble(),
        capacity: j['capacity'] ?? 0,
      );
}

class Trip {
  final int id;
  final int? vehicleId;
  final int? stationId;
  final int? priceCents;
  final String status;

  Trip({
    required this.id,
    this.vehicleId,
    this.stationId,
    this.priceCents,
    required this.status,
  });

  factory Trip.fromJson(Map<String, dynamic> j) => Trip(
        id: j['id'] ?? j['trip_id'] ?? 0,
        vehicleId: j['vehicle_id'],
        stationId: j['start_station_id'],
        priceCents: j['price_cents'],
        status: j['status'] ?? '',
      );
}
