// ============================================================
// CityFlow -- init de la flotte MongoDB (base "cityflow", collection "vehicles")
// A lancer dans le shell MONGOSH de Compass (colle tout),
// ou :  mongosh "mongodb://localhost:27017" init_fleet.js
// vehicle_id = entier unique, c'est le lien avec PostgreSQL (verifie par le code).
// ============================================================
const dbc = db.getSiblingDB('cityflow');

const validator = { $jsonSchema: {
  bsonType: 'object',
  required: ['vehicle_id', 'type', 'status', 'battery_pct'],
  properties: {
    vehicle_id:         { bsonType: 'number', description: 'entier unique, lien avec PostgreSQL' },
    type:               { enum: ['bike', 'scooter', 'car'] },
    status:             { enum: ['available', 'in_use', 'maintenance', 'low_battery', 'fault'] },
    battery_pct:        { bsonType: 'number', minimum: 0, maximum: 100 },
    current_station_id: { bsonType: ['number', 'null'] },
    lat:                { bsonType: 'number' },
    lng:                { bsonType: 'number' },
    attributes:         { bsonType: 'object' }
  }
} };

// Cree la collection avec le validateur, ou l'applique si elle existe deja.
try { dbc.createCollection('vehicles', { validator: validator }); }
catch (e) { dbc.runCommand({ collMod: 'vehicles', validator: validator }); }

// Index
dbc.vehicles.createIndex({ vehicle_id: 1 }, { unique: true });   // lien avec PostgreSQL
dbc.vehicles.createIndex({ status: 1 });
dbc.vehicles.createIndex({ current_station_id: 1 });

// Flotte de test (attributs variables selon le type)
dbc.vehicles.insertMany([
  { vehicle_id: 1, type: 'bike',    status: 'available',   battery_pct: 92, current_station_id: 1,    lat: 48.8532, lng: 2.3692, attributes: { modele: 'c1', assistance: true } },
  { vehicle_id: 2, type: 'scooter', status: 'in_use',      battery_pct: 54, current_station_id: null, lat: 48.8580, lng: 2.3470, attributes: { vmax_kmh: 25 } },
  { vehicle_id: 3, type: 'bike',    status: 'low_battery', battery_pct: 11, current_station_id: 3,    lat: 48.8674, lng: 2.3636, attributes: { modele: 'c1', assistance: true } },
  { vehicle_id: 4, type: 'car',     status: 'fault',       battery_pct: 0,  current_station_id: 4,    lat: 48.8483, lng: 2.3958, attributes: { places: 4, electrique: true } },
  { vehicle_id: 5, type: 'scooter', status: 'available',   battery_pct: 78, current_station_id: 5,    lat: 48.8449, lng: 2.3735, attributes: { vmax_kmh: 25 } }
]);

print('flotte prete : ' + dbc.vehicles.countDocuments() + ' vehicules dans cityflow.vehicles');
