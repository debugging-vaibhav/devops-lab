# Disaster Recovery Mechanism — DevOps Practical

**Vaibhav Bhardwaj | Roll No. 2301730192 | B.Tech CSE AI/ML Sec-C | DevOps & Automation Lab**

Local Python demonstration of backup, restore and failover. Requires Python 3.9+ and no third-party packages.

## Execute
```bash
python dr_manager.py init
python dr_manager.py backup
python dr_manager.py simulate-loss
python dr_manager.py restore
python dr_manager.py failover
python dr_manager.py status
```
`data/primary` is the primary service data, `backups/` stores compressed archives and SHA-256 checksums, `data/standby` is the pre-provisioned recovery node, and `active_target.txt` records the active node. `simulate-loss` moves the primary directory aside rather than deleting it.

## Recovery objectives
- Target RPO: 24 hours, assuming a daily backup schedule. Actual RPO is the age of the latest successful backup.
- Target RTO: 5 minutes for this small local demonstration. Measure outage start to service restoration during a drill.
- Retention: seven most recent local backup archives.

## Production improvements
Use encrypted off-site or immutable backups, database-consistent snapshots, access control, automated schedules, monitoring, alerting, periodic restore drills, and infrastructure-level health checks/load balancer failover. This local file-copy demo is not high availability.
