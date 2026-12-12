# CityFlow Mobile (Flutter) — app usager

Application mobile pour les **usagers** : se connecter, voir les vehicules
disponibles sur la carte, **debloquer un vehicule** (la Saga reserve + encaisse
cote serveur), consulter ses trajets et son profil.

Elle parle au meme backend que le web (services auth 8000, trips 8002,
stations 8004, fleet 8005).

## Prerequis
- Flutter SDK installe (`flutter --version`).
- Le backend CityFlow qui tourne (les 6 services + PostgreSQL + MongoDB).

## 1. Generer les dossiers de plateforme
Ce dossier contient `lib/` et `pubspec.yaml`. Genere android/ios :
```bash
cd mobile
flutter create .
flutter pub get
```

## 2. Pointer vers ton backend
Dans `lib/config.dart`, regle `host` :
- **Emulateur Android** : `10.0.2.2` (deja par defaut, = localhost du PC).
- **Vrai telephone** : l'IP LAN de ton PC (ex. `192.168.1.20`), telephone et PC
  sur le meme Wi-Fi.
- **Simulateur iOS** : `127.0.0.1`.

## 3. Autoriser le HTTP en clair (dev)
L'app appelle le backend en `http://` (pas https). Sur Android, ajoute dans
`android/app/src/main/AndroidManifest.xml`, sur la balise `<application ...>` :
```xml
<application
    android:usesCleartextTraffic="true"
    ... >
```
(Sur iOS, ajoute une exception ATS dans `ios/Runner/Info.plist` si besoin.)

## 4. Lancer
```bash
flutter run
```
Connecte-toi avec le compte de demo : **user@cityflow.local / test1234**.

## Ecrans
- **Carte** : vehicules disponibles (verts) + bornes (noires). Touche un
  vehicule -> "Debloquer et demarrer" -> appelle `POST /v1/trips` (Saga).
- **Trajets** : historique via `GET /v1/trips`.
- **Profil** : compte courant (`GET /v1/auth/me`) + deconnexion.

## Notes
- Le backend ecoute deja sur `0.0.0.0`, donc l'emulateur l'atteint via 10.0.2.2.
- En production on passerait par le gateway NGINX en HTTPS ; ici on vise les
  services directement pour la demo.
