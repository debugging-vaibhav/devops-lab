"""Pipeline guard: check required secrets exist without revealing their values."""
import os
import sys

REQUIRED = ("PAYMENT_API_TOKEN", "DATABASE_PASSWORD")

def main():
    missing = [name for name in REQUIRED if not os.environ.get(name)]
    if missing:
        print("Secret validation failed. Missing variable names: " + ", ".join(missing))
        return 1
    print("Secret validation passed. Values were not displayed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
