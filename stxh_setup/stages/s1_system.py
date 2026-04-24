"""Stage 1: System update and base packages."""

from __future__ import annotations

import os

from stxh_setup.config import BASE_PACKAGES, SEP
from stxh_setup.logger import get_logger
from stxh_setup.runner import run


def stage_1() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 1: System Update & Base Packages")
    log.log(SEP)

    run("apt update")
    run("DEBIAN_FRONTEND=noninteractive apt upgrade -y")

    run(f"DEBIAN_FRONTEND=noninteractive apt install -y {' '.join(BASE_PACKAGES)}")

    kernel_hdr = f"linux-headers-{os.uname().release}"
    r = run(f"DEBIAN_FRONTEND=noninteractive apt install -y {kernel_hdr}", check=False)
    if r.returncode != 0:
        log.log(f"  WARNING: {kernel_hdr} not available -- custom kernel, skipping")

    r = run("uname -r", capture=True)
    log.log(f"  Kernel: {r.stdout.strip()}")
    r = run("python3 --version", capture=True)
    log.log(f"  Python: {r.stdout.strip()}")
    log.log("  Stage 1 COMPLETE")
