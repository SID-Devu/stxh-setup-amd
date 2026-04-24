"""Stage 5: Swap space (~400 GB)."""

from __future__ import annotations

import os
import pathlib

from stxh_setup.checks import get_swap_total_gb
from stxh_setup.config import SEP, SWAP_FILES
from stxh_setup.logger import get_logger
from stxh_setup.runner import run


def stage_5() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 5: Swap Space (~400 GB)")
    log.log(SEP)

    current_swap = get_swap_total_gb()
    log.log(f"  Current swap: {current_swap:.1f} GB")

    if current_swap >= 350:
        log.log("  Swap already >= 350 GB -- SKIPPING")
        return

    for path, size in SWAP_FILES:
        if os.path.exists(path):
            r = run(f"swapon --show | grep '{path}'", check=False, capture=True)
            if r.returncode == 0 and path in (r.stdout or ""):
                log.log(f"  {path} ({size}) already active -- skip")
                continue
            else:
                log.log(f"  {path} exists but not active -- activating")
                run(f"chmod 600 {path}")
                run(f"mkswap {path}", check=False)
                run(f"swapon {path}", check=False)
                continue

        log.log(f"  Creating {path} ({size})...")
        run(f"fallocate -l {size} {path}")
        run(f"chmod 600 {path}")
        run(f"mkswap {path}")
        run(f"swapon {path}")

    fstab = pathlib.Path("/etc/fstab").read_text()
    for path, _ in SWAP_FILES:
        if path not in fstab:
            log.log(f"  Adding {path} to /etc/fstab")
            with open("/etc/fstab", "a") as f:
                f.write(f"{path}    none    swap    sw    0    0\n")

    sysctl_conf = pathlib.Path("/etc/sysctl.conf").read_text()
    for setting in ["vm.swappiness=100", "vm.overcommit_memory=1"]:
        key = setting.split("=")[0]
        if key not in sysctl_conf:
            with open("/etc/sysctl.conf", "a") as f:
                f.write(f"{setting}\n")
    run("sysctl -p", check=False)

    final_swap = get_swap_total_gb()
    log.log(f"  Final swap: {final_swap:.1f} GB")
    log.log("  Stage 5 COMPLETE")
