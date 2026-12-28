"""Mercado Pago Checkout integration. Token only from environment."""
import json, os, urllib.request
MP_TOKEN = os.environ.get("MP_ACCESS_TOKEN", "")
def create_preference(title, amount, external_reference):
    if float(amount) <= 0: return {"status": "invalid_amount"}
    if not MP_TOKEN:
        return {"status": "not_configured", "message": "Set MP_ACCESS_TOKEN to enable real payments"}
    body = json.dumps({"items": [{"title": title, "quantity": 1, "unit_price": float(amount), "currency_id": "MXN"}],
                       "external_reference": str(external_reference)}).encode()
    req = urllib.request.Request("https://api.mercadopago.com/checkout/preferences", data=body,
        headers={"Authorization": f"Bearer {MP_TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read())
    return {"status": "created", "preference_id": data.get("id"), "checkout_url": data.get("init_point")}
