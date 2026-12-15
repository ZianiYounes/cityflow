"""Couche services : regle de decision anti-fraude (logique metier isolee)."""
THRESHOLD_CENTS = 8000


def evaluate(amount_cents):
    score = min(1.0, amount_cents / 10000.0)
    approved = amount_cents <= THRESHOLD_CENTS
    reason = "ok" if approved else "montant anormalement eleve"
    return approved, reason, score
