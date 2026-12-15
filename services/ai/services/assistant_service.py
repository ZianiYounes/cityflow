"""Couche services : assistant a regles (reponses live deterministes)."""
import re
import unicodedata


def _norm(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t)


_KNOWLEDGE = ("comment", "pourquoi", "tarif", "prix", "combien", "cout", "coute",
              "fonctionne", "securise", "paiement", "batterie", "panne", "nfc",
              "qr", "role", "kafka", "spark", "stockage", "fichier")
_AVAILABILITY = ("proche", "dispo", "disponible", "ou est", "ou sont", "je veux",
                 "trouve", "louer", "reserver", "velo", "trottinette", "trotinette",
                 "voiture", "scooter")


def rule_answer(message):
    """None -> on laisse le RAG repondre."""
    m = _norm(message)
    if any(w in m for w in ("bonjour", "salut", "hello", "coucou", "bonsoir")):
        return ("Bonjour, je suis l'assistant CityFlow. Pose-moi une question sur le "
                "deblocage, les tarifs, le paiement, les pannes ou la batterie.")
    if any(w in m for w in _KNOWLEDGE):
        return None
    if any(w in m for w in _AVAILABILITY):
        return ("Pour voir les vehicules disponibles pres de toi, ouvre l'onglet "
                "Explorer : la carte affiche les velos et trottinettes autour de ta position.")
    if any(w in m for w in ("mon trajet", "suivi", "suivre", "en cours", "ma course")):
        return "Ton trajet en cours est visible dans l'onglet Trajets, avec le minuteur et le cout."
    return None
