#!/usr/bin/env python3
from pathlib import Path
import argparse, hashlib, json, shutil, tarfile, os
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parent
PRIMARY=ROOT/"data/primary"; STANDBY=ROOT/"data/standby"; BACKUPS=ROOT/"backups"
ACTIVE=ROOT/"active_target.txt"; LOG=ROOT/"logs/dr_events.log"; LOST=ROOT/"data/lost_primary"
def log(event,detail=""):
    LOG.parent.mkdir(parents=True,exist_ok=True)
    with LOG.open("a") as f: f.write(f"{datetime.now(timezone.utc).isoformat()} | {event} | {detail}\n")
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(65536),b""): h.update(b)
    return h.hexdigest()
def init():
    PRIMARY.mkdir(parents=True,exist_ok=True); STANDBY.mkdir(parents=True,exist_ok=True); BACKUPS.mkdir(exist_ok=True)
    if not ACTIVE.exists(): ACTIVE.write_text("primary\n")
    log("INIT","initialized"); print("Initialized primary and standby data.")
def backup():
    if not PRIMARY.exists() or not any(PRIMARY.iterdir()): raise SystemExit("ERROR: primary data missing; backup aborted")
    BACKUPS.mkdir(exist_ok=True); stamp=datetime.now().strftime("%Y%m%d_%H%M%S")
    arc=BACKUPS/f"primary_{stamp}.tar.gz"
    with tarfile.open(arc,"w:gz") as t: t.add(PRIMARY,arcname="primary")
    checksum=sha(arc); (BACKUPS/(arc.name+".sha256")).write_text(checksum+"  "+arc.name+"\n")
    arcs=sorted(BACKUPS.glob("primary_*.tar.gz"))
    for old in arcs[:-7]:
        old.unlink(missing_ok=True); (BACKUPS/(old.name+".sha256")).unlink(missing_ok=True)
    log("BACKUP_SUCCESS",f"{arc.name} sha256={checksum}")
    print("Backup created:",arc.relative_to(ROOT)); print("SHA-256:",checksum)
def restore():
    arcs=sorted(BACKUPS.glob("primary_*.tar.gz"))
    if not arcs: raise SystemExit("ERROR: no backup archive")
    arc=arcs[-1]; checksumfile=BACKUPS/(arc.name+".sha256")
    if not checksumfile.exists() or checksumfile.read_text().split()[0]!=sha(arc): raise SystemExit("ERROR: checksum mismatch")
    stage=ROOT/"data/restore_staging"; shutil.rmtree(stage,ignore_errors=True); stage.mkdir()
    with tarfile.open(arc,"r:gz") as t:
        for m in t.getmembers():
            dest=(stage/m.name).resolve()
            if not str(dest).startswith(str(stage.resolve())+os.sep): raise SystemExit("ERROR: unsafe archive path")
        try: t.extractall(stage,filter="data")  # Python 3.12+: safe-extraction filter
        except TypeError: t.extractall(stage)  # older Python: paths already validated above
    restored=stage/"primary"
    if not restored.exists(): raise SystemExit("ERROR: archive missing primary directory")
    shutil.rmtree(PRIMARY,ignore_errors=True); shutil.move(str(restored),str(PRIMARY)); shutil.rmtree(stage,ignore_errors=True)
    log("RESTORE_SUCCESS",arc.name); print("Restored from:",arc.name); print("SHA-256 verified:",sha(arc)); print("Primary data is available.")
def simulate_loss():
    if PRIMARY.exists():
        shutil.rmtree(LOST,ignore_errors=True); shutil.move(str(PRIMARY),str(LOST))
    log("PRIMARY_OUTAGE","primary moved aside, not deleted"); print("Simulated outage: primary is unavailable (data preserved in lost_primary).")
def failover():
    if not STANDBY.exists() or not any(STANDBY.iterdir()): raise SystemExit("ERROR: standby empty")
    ACTIVE.write_text("standby\n"); log("FAILOVER","active target switched to standby")
    print("Failover complete. Active target:",ACTIVE.read_text().strip())
def status():
    active=ACTIVE.read_text().strip() if ACTIVE.exists() else "unset"
    arcs=sorted(BACKUPS.glob("primary_*.tar.gz"))
    print("Active target:",active); print("Primary available:",PRIMARY.exists())
    print("Standby populated:",STANDBY.exists() and any(STANDBY.iterdir()))
    print("Latest backup:",arcs[-1].name if arcs else "none")
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("action",choices=["init","backup","restore","simulate-loss","failover","status"])
    a=p.parse_args(); globals()[a.action.replace("-","_")]()
