"""Stage 2: Copy R1models from network share (~206 GB)."""

from __future__ import annotations

import os

from stxh_setup.config import SEP, SMB_SHARE
from stxh_setup.logger import get_logger
from stxh_setup.runner import get_real_home, get_real_user, run


def stage_2() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 2: Copy R1models from Network Share (~206 GB)")
    log.log(SEP)

    smb_user = os.environ.get("SMB_USER", "")
    smb_pass = os.environ.get("SMB_PASS", "")

    home = get_real_home()
    target = os.path.join(home, "R1models")
    user = get_real_user()

    if not smb_user:
        smb_user = input("  Enter SMB username (e.g. user@amd.com): ").strip()
    if not smb_pass:
        import getpass
        smb_pass = getpass.getpass("  Enter SMB password: ").strip()

    if os.path.isdir(target):
        r = run(f"find {target} -type f | wc -l", capture=True)
        count = int(r.stdout.strip())
        if count > 2900:
            log.log(f"  R1models already exists with {count} files -- SKIPPING copy")
            return
        log.log(f"  R1models exists but only has {count} files -- proceeding with copy")

    os.makedirs(target, exist_ok=True)
    mnt = "/mnt/atg_r1models"
    os.makedirs(mnt, exist_ok=True)

    log.log("  Mounting network share...")
    mount_cmd = (
        f"mount.cifs {SMB_SHARE} {mnt} "
        f"-o username={smb_user},password='{smb_pass}',vers=2.1"
    )
    result = run(mount_cmd, check=False)

    if result.returncode != 0:
        log.log("  mount.cifs failed -- trying with vers=3.0")
        mount_cmd = mount_cmd.replace("vers=2.1", "vers=3.0")
        run(mount_cmd)

    src = os.path.join(mnt, "Sudheer_Devu", "R1models")
    log.log(f"  Copying from {src} to {target}...")
    log.log("  This will take 30-90 minutes depending on network speed.")

    result = run(
        f"rsync -ah --inplace --partial --progress {src}/ {target}/",
        timeout=14400,
        check=False,
    )
    if result.returncode not in (0, 23, 24):
        raise RuntimeError(f"rsync failed with exit code {result.returncode}")
    run(f"chown -R {user}:{user} {target}")

    run(f"umount {mnt}", check=False)
    run(f"rmdir {mnt}", check=False)

    r = run(f"find {target} -type f | wc -l", capture=True)
    r2 = run(f"du -sh {target}", capture=True)
    log.log(f"  Copied: {r.stdout.strip()} files, {r2.stdout.strip().split()[0]}")
    log.log("  Stage 2 COMPLETE")
