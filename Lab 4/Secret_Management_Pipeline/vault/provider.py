"""Environment-backed secret provider.

In production, replace this adapter with a cloud secret manager or Vault client.
The application receives secrets at runtime and never reads a committed secret file.
"""
import os

REQUIRED = ("PAYMENT_API_TOKEN", "DATABASE_PASSWORD")

class SecretError(RuntimeError):
    pass

def get_secret(name: str) -> str:
    if name not in REQUIRED:
        raise SecretError("Unknown secret name")
    value = os.environ.get(name)
    if not value:
        raise SecretError(f"Required secret is unavailable: {name}")
    return value

def validate_runtime_secrets():
    return {name: get_secret(name) for name in REQUIRED}
