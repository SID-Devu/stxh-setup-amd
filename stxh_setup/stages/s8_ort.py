"""Stage 8: Custom ONNX Runtime 1.25.0 build with MIGraphX fixes."""

from __future__ import annotations

import glob
import os
import pathlib

from stxh_setup.checks import is_ort_custom_installed, is_ort_migraphx_available
from stxh_setup.config import ENV_VARS, ORT_BUILD_CMD_TEMPLATE, SEP
from stxh_setup.logger import get_logger
from stxh_setup.runner import get_real_home, get_real_user, run, run_as_user


def stage_8() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 8: Custom ONNX Runtime 1.25.0 Build")
    log.log(SEP)

    if is_ort_custom_installed() and is_ort_migraphx_available():
        log.log("  ORT 1.25.0 with MIGraphX EP already installed -- SKIPPING")
        return

    home = get_real_home()
    ort_dir = os.path.join(home, "ort_build")
    user = get_real_user()

    wheel_glob = os.path.join(ort_dir, "build", "Release", "dist", "onnxruntime_migraphx-*.whl")
    existing_wheels = glob.glob(wheel_glob)
    if existing_wheels:
        log.log(f"  Found existing wheel: {existing_wheels[0]}")
        log.log("  Installing existing wheel...")
        run_as_user(f"pip install --force-reinstall {existing_wheels[0]}")
        if is_ort_migraphx_available():
            log.log("  ORT MIGraphX EP verified from existing wheel")
            log.log("  Stage 8 COMPLETE")
            return
        log.log("  Existing wheel does not provide MIGraphX EP -- rebuilding")

    if not os.path.isdir(ort_dir):
        log.log("  Cloning ONNX Runtime source...")
        run_as_user(f"git clone https://github.com/microsoft/onnxruntime.git {ort_dir}")
    else:
        log.log(f"  ORT source already at {ort_dir}")

    # ── Fix B: hipMallocManaged allocator ────────────────────────────
    allocator_path = os.path.join(
        ort_dir, "onnxruntime", "core", "providers", "migraphx",
        "migraphx_allocator.cc",
    )
    if os.path.exists(allocator_path):
        alloc_text = pathlib.Path(allocator_path).read_text()
        if "hipMallocManaged" not in alloc_text:
            old_pattern = "HIP_CALL_THROW(hipMalloc((void**)&p, size));"
            if old_pattern not in alloc_text:
                log.log("  WARNING: Fix B pattern not found -- ORT source may have changed")
            else:
                log.log("  Applying Fix B: hipMallocManaged allocator...")
                alloc_text = alloc_text.replace(
                    old_pattern,
                    (
                        "hipError_t err = hipMallocManaged((void**)&p, size, hipMemAttachGlobal);\n"
                        "    if (err != hipSuccess) {\n"
                        "        HIP_CALL_THROW(hipMalloc((void**)&p, size));\n"
                        "    }"
                    ),
                )
                pathlib.Path(allocator_path).write_text(alloc_text)
                log.log("  Fix B applied")
        else:
            log.log("  Fix B already present in allocator")

    # ── Fix C: C++20 lambda capture ──────────────────────────────────
    ep_path = os.path.join(
        ort_dir, "onnxruntime", "core", "providers", "migraphx",
        "migraphx_execution_provider.cc",
    )
    if os.path.exists(ep_path):
        ep_text = pathlib.Path(ep_path).read_text()
        if "[=]" in ep_text and "[=, this]" not in ep_text:
            log.log("  Applying Fix C: C++20 lambda capture...")
            ep_text = ep_text.replace("[=]", "[=, this]")
            pathlib.Path(ep_path).write_text(ep_text)
            log.log("  Fix C applied")

    # ── Build ────────────────────────────────────────────────────────
    nproc = os.cpu_count() or 8
    build_cmd = ORT_BUILD_CMD_TEMPLATE.format(nproc=nproc)

    log.log(f"  Building ORT (using {nproc} cores)...")
    log.log("  This will take 60-90 minutes. Go get coffee.")

    for key, val in ENV_VARS.items():
        os.environ[key] = val

    run_as_user(f"cd {ort_dir} && {build_cmd}", timeout=7200)

    wheels = glob.glob(wheel_glob)
    if not wheels:
        log.log("  ERROR: No wheel found after build!")
        return

    log.log(f"  Installing wheel: {wheels[0]}")
    run_as_user(f"pip install --force-reinstall {wheels[0]}")

    r = run_as_user(
        "python3 -c \"import onnxruntime; "
        "print(onnxruntime.__version__, onnxruntime.get_available_providers())\"",
        capture=True,
        check=False,
    )
    log.log(f"  ORT check: {(r.stdout or 'FAILED').strip()}")
    log.log("  Stage 8 COMPLETE")
