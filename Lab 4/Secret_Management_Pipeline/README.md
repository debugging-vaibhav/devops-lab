# Secret Management for Pipeline and Deployments

**Vaibhav Bhardwaj | Roll No. 2301730192 | B.Tech CSE AI/ML Sec-C | DevOps & Automation Lab**

## Aim
Demonstrate secure handling of deployment credentials using an environment-backed secret provider, with a GitHub Actions workflow that injects repository secrets at runtime.

## Security model
- Secret values are not committed to Git.
- `.env.example` contains variable names only.
- `.gitignore` excludes local `.env` files and vault material.
- Pipeline checks only whether required values exist; it never prints values.
- The application reads secrets at runtime and reports only whether configuration is present.
- Missing secrets cause a fail-closed error.

## Local demonstration
Python 3.9+; no third-party packages.

macOS/Linux:
```bash
export PAYMENT_API_TOKEN='TEST_TOKEN_123'
export DATABASE_PASSWORD='TEST_DB_456'
python -m pipeline.check_secrets
python -m pipeline.deploy
python -m unittest discover -s tests -v
unset PAYMENT_API_TOKEN DATABASE_PASSWORD
```

Use disposable test values only. Never paste production credentials into terminal history, source code, screenshots, or chat.

## GitHub Actions setup
1. Push the project to a private or appropriately protected repository.
2. Open repository Settings -> Secrets and variables -> Actions.
3. Add `PAYMENT_API_TOKEN` and `DATABASE_PASSWORD` as Actions secrets.
4. Push to `main` to run the workflow. For production, prefer environment-scoped secrets, required reviewers, protected branches, and OIDC federation to a cloud secret manager where supported.

## Production vault integration
Replace `vault/provider.py` with a provider that authenticates to HashiCorp Vault or a cloud secret manager using workload identity/OIDC. Grant the workload access only to the exact secret paths it needs. Do not put vault tokens or cloud credentials in the repository.

## Security controls
- Least privilege and environment separation.
- Short-lived credentials and rotation.
- No secret values in logs, artifacts, command-line arguments, or exception messages.
- Secret scanning and immediate revocation after exposure.
- Restrict who can edit workflows and access deployment environments.

## Scope and limitations
This practical uses environment variables as a local secret-store adapter and test-only dummy credentials. It does not connect to a live HashiCorp Vault/AWS Secrets Manager/Azure Key Vault/GCP Secret Manager. GitHub Actions workflow is provided but must be pushed to a repository and configured with Actions secrets before a hosted run. Environment variables reduce source-code exposure but are not a full replacement for a dedicated production vault.
