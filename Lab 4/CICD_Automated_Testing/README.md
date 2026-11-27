# Automated Testing in a CI/CD Pipeline — DevOps Practical

**Vaibhav Bhardwaj | Roll No. 2301730192 | B.Tech CSE AI/ML Sec-C | DevOps & Automation Lab**

## Objective
Run unit and integration tests automatically on every push and pull request to `main`. Deployment packaging is gated so it runs only after both test jobs pass.

## Application
A small Python inventory HTTP service with `/health`, `/stock/<item>` and `POST /stock` endpoints. It uses only the Python standard library.

## Run locally
```bash
python -m unittest tests.test_unit -v
python -m unittest tests.test_integration -v
python -m unittest discover -s tests -v
python src/inventory.py
```

## Pipeline design
1. `unit-tests`: checks business logic and validation.
2. `integration-tests`: depends on unit tests and checks HTTP routes and request/response behaviour.
3. `deploy-staging`: depends on both test jobs. GitHub Actions skips it if either required job fails. On push to `main` or manual run, it packages the app as a workflow artifact. Pull requests run tests but do not deploy.

## GitHub setup
1. Create a GitHub repository.
2. Add this project and push to branch `main`.
3. Open Actions and inspect the workflow run.
4. Introduce a deliberate failing assertion to verify deployment is skipped; revert the change and confirm a green run.

## Gate behaviour
- Unit test failure -> integration/deploy jobs do not proceed (integration depends on unit).
- Integration test failure -> deploy job is skipped.
- Both pass -> staging artifact is packaged and uploaded.

## Limitation
This is a CI/CD deployment gate demonstration. It uploads a staging build artifact; it does not deploy to a live cloud server. A real deployment step can replace the artifact step after configuring environment secrets and a protected staging environment.
