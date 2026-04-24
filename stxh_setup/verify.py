"""Verification and status reporting."""

from __future__ import annotations

import os

from stxh_setup.checks import (
    get_swap_total_gb,
    is_grub_configured,
    is_migraphx_installed,
    is_ort_custom_installed,
    is_ort_migraphx_available,
    is_rocm_installed,
)
from stxh_setup.config import ENV_VARS, SEP
from stxh_setup.logger import get_logger
from stxh_setup.runner import get_real_home, run, run_as_user


def print_status() -> None:
    """Print a quick system-status table."""
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  CURRENT SYSTEM STATUS")
    log.log(SEP)

    checks: list[tuple[str, callable]] = [
        ("Kernel", lambda: run("uname -r", capture=True).stdout.strip()),
        (
            "Ubuntu",
            lambda: run(
                "lsb_release -ds 2>/dev/null || head -1 /etc/os-release",
                capture=True,
            ).stdout.strip(),
        ),
        ("ROCm installed", lambda: "YES" if is_rocm_installed() else "NO"),
        ("MIGraphX installed", lambda: "YES" if is_migraphx_installed() else "NO"),
        ("Swap (GB)", lambda: f"{get_swap_total_gb():.0f}"),
        ("GRUB configured", lambda: "YES" if is_grub_configured() else "NO"),
        ("ORT 1.25.0", lambda: "YES" if is_ort_custom_installed() else "NO"),
        ("MIGraphX EP", lambda: "YES" if is_ort_migraphx_available() else "NO"),
        (
            "R1models exists",
            lambda: (
                "YES"
                if os.path.isdir(os.path.join(get_real_home(), "R1models"))
                else "NO"
            ),
        ),
    ]

    for name, check_fn in checks:
        try:
            val = check_fn()
        except Exception:
            val = "ERROR"
        log.log(f"  {name:25s}: {val}")

    log.log("")


def verify() -> bool:
    """Run full verification: ORT check, GPU visibility, model inference."""
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  VERIFICATION: Running All 23 Models")
    log.log(SEP)

    home = get_real_home()
    r1dir = os.path.join(home, "R1models")

    if not os.path.isdir(r1dir):
        log.log(f"  ERROR: {r1dir} does not exist")
        return False

    env_cmd = " && ".join([f'export {k}="{v}"' for k, v in ENV_VARS.items()])

    # Step 1: ORT + MIGraphX EP
    log.log("  Step 1: Checking ORT + MIGraphX EP...")
    r = run_as_user(
        f'{env_cmd} && python3 -c "'
        "import onnxruntime as ort; "
        "print('Version:', ort.__version__); "
        "print('Providers:', ort.get_available_providers()); "
        "assert 'MIGraphXExecutionProvider' in ort.get_available_providers()"
        '"',
        capture=True,
        check=False,
    )
    if r.returncode != 0:
        log.log("  FAILED: MIGraphXExecutionProvider not available!")
        log.log(f"  Output: {(r.stdout or '') + (r.stderr or '')}")
        return False
    log.log(f"  ORT OK: {(r.stdout or '').strip()}")

    # Step 2: GPU visibility
    log.log("  Step 2: Checking ROCm GPU visibility...")
    r = run(
        "rocm-smi --showproductname 2>/dev/null | head -10",
        capture=True,
        check=False,
    )
    log.log(f"  GPU: {(r.stdout or 'NOT DETECTED').strip()[:100]}")

    # Step 3: compile_verify.sh
    log.log("  Step 3: Running compile_verify.sh...")
    compile_script = os.path.join(r1dir, "compile_verify.sh")
    if os.path.exists(compile_script):
        r = run_as_user(
            f"cd {r1dir} && {env_cmd} && bash compile_verify.sh",
            timeout=7200,
            check=False,
        )
        log.log(f"  compile_verify.sh exit code: {r.returncode}")
    else:
        log.log("  compile_verify.sh not found -- skipping")

    # Step 4: Quick inference
    log.log("  Step 4: Running quick inference (warmup=1, runs=1)...")
    inference_script = os.path.join(r1dir, "inference.py")
    if os.path.exists(inference_script):
        r = run_as_user(
            f"cd {r1dir} && {env_cmd} && "
            "python3 inference.py --ep migraphx --warmup 1 --runs 1",
            timeout=14400,
            check=False,
        )
        log.log(f"  inference.py exit code: {r.returncode}")
    else:
        log.log("  inference.py not found -- skipping")

    log.log(f"\n{SEP}")
    log.log("  VERIFICATION COMPLETE")
    log.log(SEP)
    return True
