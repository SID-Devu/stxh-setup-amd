"""Stage 4: MIGraphX installation."""

from __future__ import annotations

from stxh_setup.checks import is_migraphx_installed
from stxh_setup.config import SEP
from stxh_setup.logger import get_logger
from stxh_setup.runner import run


def stage_4() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 4: MIGraphX")
    log.log(SEP)

    if is_migraphx_installed():
        log.log("  MIGraphX already installed -- SKIPPING")
        return

    run("DEBIAN_FRONTEND=noninteractive apt install -y migraphx migraphx-dev")

    r = run("dpkg -l migraphx | grep '^ii'", capture=True)
    log.log(f"  {r.stdout.strip()}")
    log.log("  Stage 4 COMPLETE")
