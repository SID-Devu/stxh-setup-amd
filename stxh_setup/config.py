"""Centralised constants for all stages."""

from __future__ import annotations

import os
import sys

SEP = "=" * 78

R1MODELS_DIR = os.path.expanduser("~/R1models")
ORT_BUILD_DIR = os.path.expanduser("~/ort_build")
LOG_DIR = os.path.join(R1MODELS_DIR, "logs")

# ── Network share ────────────────────────────────────────────────────
SMB_SHARE = "//park-corp/ATG-Public"
SMB_REMOTE_PATH = "Sudheer_Devu/R1models"

# ── ROCm ─────────────────────────────────────────────────────────────
ROCM_VERSION = "7.2"
ROCM_REPO_URL = f"https://repo.radeon.com/rocm/apt/{ROCM_VERSION}"
AMDGPU_REPO_URL = "https://repo.radeon.com/amdgpu/30.30/ubuntu"
GRAPHICS_REPO_URL = f"https://repo.radeon.com/graphics/{ROCM_VERSION}/ubuntu"

# ── Environment variables written to ~/.bashrc ───────────────────────
ENV_VARS: dict[str, str] = {
    "HSA_XNACK": "1",
    "no_system_mem_limit": "Y",
    "MIGRAPHX_GPU_HIP_FLAGS": (
        "-ftemplate-depth=2048 -Wno-error=stack-exhausted "
        "-Wno-stack-exhausted"
    ),
    "MIGRAPHX_GPU_COMPILE_PARALLEL": "1",
}

BASHRC_BLOCK = """
# === Strix Halo R1 Models Environment ===
export HSA_XNACK=1
export no_system_mem_limit=Y
export MIGRAPHX_GPU_HIP_FLAGS="-ftemplate-depth=2048 -Wno-error=stack-exhausted -Wno-stack-exhausted"
export MIGRAPHX_GPU_COMPILE_PARALLEL=1
# === End R1 Models Environment ===
"""

# ── GRUB ─────────────────────────────────────────────────────────────
GRUB_LINUX_DEFAULT = (
    "biosdevname=0 amdgpu.gttsize=28672 amdgpu.no_system_mem_limit=1 "
    "iommu=pt processor.max_cstate=1 idle=nomwait split_lock_detect=off "
    "transparent_hugepage=madvise"
)

XEN_DEFAULT = (
    "dom0=pvh dom0_mem=30G smt=on cpufreq=xen:performance "
    "sched=credit2 dom0_max_vcpus=32"
)

# ── Swap ─────────────────────────────────────────────────────────────
SWAP_FILES: list[tuple[str, str]] = [
    ("/swap.img", "8G"),
    ("/swapfile", "30G"),
    ("/swapfile200g", "200G"),
    ("/swapfile2", "162G"),
]

# ── Stage 1 packages ────────────────────────────────────────────────
BASE_PACKAGES: list[str] = [
    "build-essential", "cmake", "git", "wget", "curl",
    "python3", "python3-pip", "python3-venv", "python3-dev",
    "pkg-config", "libssl-dev", "libffi-dev",
    "cifs-utils", "smbclient",
    "pciutils", "lsb-release", "software-properties-common",
    "dkms",
    "libglib2.0-0", "libsm6", "libxext6", "libxrender1",
    "libsndfile1", "ffmpeg",
    "numactl", "hwloc",
]

# ── ORT build ────────────────────────────────────────────────────────
ORT_BUILD_CMD_TEMPLATE = (
    "python3 tools/ci_build/build.py "
    "--config Release "
    "--use_migraphx --migraphx_home /opt/rocm "
    "--rocm_home /opt/rocm "
    "--build_dir ./build "
    "--build_wheel "
    "--skip_tests "
    "--allow_running_as_root "
    "--parallel {nproc} "
    '--cmake_extra_defines CMAKE_HIP_ARCHITECTURES=gfx1151 '
    'CMAKE_CXX_FLAGS="-Wno-error=free-nonheap-object -Wno-error=deprecated"'
)

# ── PEP 668 marker path ─────────────────────────────────────────────
PEP668_MARKER = (
    f"/usr/lib/python{sys.version_info.major}.{sys.version_info.minor}"
    "/EXTERNALLY-MANAGED"
)
