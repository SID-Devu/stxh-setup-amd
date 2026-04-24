"""Stage 6: GRUB kernel parameters."""

from __future__ import annotations

import datetime
import os
import pathlib
import re
import shutil

from stxh_setup.checks import is_grub_configured
from stxh_setup.config import GRUB_LINUX_DEFAULT, SEP, XEN_DEFAULT
from stxh_setup.logger import get_logger
from stxh_setup.runner import run


def stage_6() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 6: GRUB Kernel Parameters")
    log.log(SEP)

    if is_grub_configured():
        log.log("  GRUB already configured with amdgpu.gttsize -- SKIPPING")
        return

    grub_path = "/etc/default/grub"
    grub_text = pathlib.Path(grub_path).read_text()

    backup = grub_path + ".bak." + datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy2(grub_path, backup)
    log.log(f"  Backed up {grub_path} to {backup}")

    new_line = f'GRUB_CMDLINE_LINUX_DEFAULT="{GRUB_LINUX_DEFAULT}"'
    grub_text = re.sub(
        r"^GRUB_CMDLINE_LINUX_DEFAULT=.*$",
        new_line,
        grub_text,
        flags=re.MULTILINE,
    )
    pathlib.Path(grub_path).write_text(grub_text)
    log.log("  Set GRUB_CMDLINE_LINUX_DEFAULT")

    xen_cfg = "/etc/default/grub.d/xen.cfg"
    if os.path.exists("/sys/hypervisor/type"):
        os.makedirs(os.path.dirname(xen_cfg), exist_ok=True)
        with open(xen_cfg, "w") as f:
            f.write(f'GRUB_CMDLINE_XEN_DEFAULT="{XEN_DEFAULT}"\n')
        log.log(f"  Wrote Xen config to {xen_cfg}")

    run("update-grub")
    log.log("  Stage 6 COMPLETE")
    log.log("  NOTE: A REBOOT is required for GRUB changes to take effect.")
