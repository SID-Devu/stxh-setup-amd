"""Stage 3: GPU driver + ROCm 7.2."""

from __future__ import annotations

from stxh_setup.checks import is_rocm_installed
from stxh_setup.config import AMDGPU_REPO_URL, ROCM_REPO_URL, SEP
from stxh_setup.logger import get_logger
from stxh_setup.runner import get_real_user, run


def stage_3() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 3: GPU Driver + ROCm 7.2")
    log.log(SEP)

    if is_rocm_installed():
        log.log("  ROCm 7.2 already installed -- SKIPPING")
        return

    log.log("  Adding GPG key...")
    run("mkdir -p /etc/apt/keyrings")
    run(
        "wget -qO - https://repo.radeon.com/rocm/rocm.gpg.key | "
        "gpg --dearmor | tee /etc/apt/keyrings/rocm.gpg > /dev/null"
    )

    log.log("  Adding AMDGPU driver repository...")
    with open("/etc/apt/sources.list.d/amdgpu.list", "w") as f:
        f.write(
            f"deb [arch=amd64,i386 signed-by=/etc/apt/keyrings/rocm.gpg] "
            f"{AMDGPU_REPO_URL} noble main\n"
        )

    log.log("  Adding ROCm repository...")
    with open("/etc/apt/sources.list.d/rocm.list", "w") as f:
        f.write(
            f"deb [arch=amd64 signed-by=/etc/apt/keyrings/rocm.gpg] "
            f"{ROCM_REPO_URL} noble main\n"
        )

    log.log("  Setting package priority...")
    with open("/etc/apt/preferences.d/rocm-pin-600", "w") as f:
        f.write("Package: *\nPin: release o=repo.radeon.com\nPin-Priority: 600\n")

    run("apt update")

    r = run("lsmod | grep amdgpu", check=False, capture=True)
    if r.returncode == 0 and "amdgpu" in (r.stdout or ""):
        log.log("  amdgpu driver already loaded in kernel -- skipping DKMS build")
    else:
        log.log("  Installing amdgpu-dkms (GPU driver)...")
        run("DEBIAN_FRONTEND=noninteractive apt install -y amdgpu-dkms")

    log.log("  Installing ROCm metapackage...")
    run("DEBIAN_FRONTEND=noninteractive apt install -y rocm")

    user = get_real_user()
    run(f"usermod -aG render,video {user}")

    r = run("cat /opt/rocm/.info/version", capture=True)
    log.log(f"  ROCm version: {r.stdout.strip()}")
    log.log("  Stage 3 COMPLETE")
    log.log("  NOTE: A REBOOT is required after this stage.")
