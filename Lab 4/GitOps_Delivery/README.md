# GitOps-Based Delivery Practical

**Vaibhav Bhardwaj | Roll No. 2301730192 | B.Tech CSE AI/ML Sec-C | DevOps & Automation Lab**

## Aim
Use a Git repository as the single source of truth for declarative deployment configuration and demonstrate automated reconciliation.

## Design
- `manifests/deployment.json` is the desired deployment state stored in Git.
- `cluster_state.json` represents the simulated live cluster state.
- `gitops/controller.py` is the reconciliation controller. It compares desired and actual state and applies changes when they differ.
- Every reconciliation records the Git commit revision and action in `evidence/reconciliation.log`.

## Run
Python 3.9+ and Git are required. No third-party Python packages are used.

```bash
python -m gitops.demo
```

The demo initializes the simulated cluster from the Git manifest, deliberately changes replicas and image outside Git, runs reconciliation to repair the drift, and runs it once more to demonstrate an idempotent no-op.

## Run controller continuously
```bash
python -m gitops.controller --interval 2
```
Stop with Ctrl+C. The controller polls the committed desired-state file and reconciles the simulated cluster state.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## GitOps workflow
1. Developer changes declarative manifest.
2. Change is committed to Git.
3. Reconciliation controller reads the desired state from the repository.
4. Controller compares it with the actual state.
5. Controller applies differences; repeated runs converge to the desired state.
6. Manual drift is corrected on the next reconciliation.

## Advantages
- Git provides version history, review, and auditability.
- Desired state is reproducible and can be rolled back with a Git revert.
- Continuous reconciliation detects and repairs configuration drift.
- Declarative configuration reduces undocumented manual changes.

## Limitations
- Controller access to the cluster and repository must be secured.
- Reconciliation delay depends on polling or webhook configuration.
- Secrets must not be committed in plaintext.
- Conflicting changes, schema errors, and unavailable dependencies can block convergence.
- This practical simulates cluster state in local JSON files; it does not deploy to Kubernetes or run Argo CD/Flux.

## Production extension
Use Kubernetes manifests/Helm or Kustomize in Git and a controller such as Argo CD or Flux. Configure RBAC, secret management, health checks, policy validation, and monitoring.
