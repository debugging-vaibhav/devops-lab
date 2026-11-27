"""Example deployment workload that consumes credentials without printing them."""
from vault.provider import validate_runtime_secrets

def start():
    secrets = validate_runtime_secrets()
    # Use values to initialize clients. Never print, return, or log the values.
    payment_client_configured = bool(secrets["PAYMENT_API_TOKEN"])
    database_configured = bool(secrets["DATABASE_PASSWORD"])
    return {
        "status": "ready",
        "payment_client_configured": payment_client_configured,
        "database_configured": database_configured,
    }
