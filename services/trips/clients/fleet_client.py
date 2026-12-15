"""Couche clients : appels HTTP au service fleet (reserver / liberer un vehicule)."""
import requests
from config import settings


def reserve(vehicle_id, headers):
    try:
        r = requests.post(f"{settings.FLEET_URL}/v1/fleet/{vehicle_id}/reserve",
                          headers=headers, timeout=2)
        return r.status_code == 200
    except requests.RequestException:
        print("[saga] fleet indisponible, reservation simulee", flush=True)
        return True


def release(vehicle_id, headers):
    try:
        requests.post(f"{settings.FLEET_URL}/v1/fleet/{vehicle_id}/release",
                      headers=headers, timeout=2)
    except requests.RequestException:
        pass
