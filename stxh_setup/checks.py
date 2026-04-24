"""Pre-flight checks -- detect what is already installed/configured."""

from __future__ import annotations

import os
import re

from stxh_setup.runner import run, run_as_user


def is_rocm_installed() -> bool:
    r = run("cat /opt/rocm/.info/version 2>/dev/null", check=False, capture=True)
    return r.returncode == 0 and "7.2" in (r.stdout or "")


def is_migraphx_installed() -> bool:
    r = run("dpkg -l migraphx 2>/dev/null | grep '^ii'", check=False, capture=True)
    return r.returncode == 0


def get_swap_total_gb() -> float:
    r = run("swapon --show=SIZE --noheadings --bytes 2>/dev/null", check=False, capture=True)
    if r.returncode != 0 or not r.stdout:
        return 0.0
    total = 0
    for line in r.stdout.strip().split("\n"):
        line = line.strip()
        if line.isdigit():
            total += int(line)
    return total / (1024 ** 3)


def is_grub_configured() -> bool:
    r = run("grep 'amdgpu.gttsize' /etc/default/grub 2>/dev/null", check=False, capture=True)
    return r.returncode == 0


def is_ort_custom_installed() -> bool:
    r = run_as_user(
        "python3 -c \"import onnxruntime; print(onnxruntime.__version__)\"",
        capture=True,
        check=False,
    )
    return r.returncode == 0 and "1.25" in (r.stdout or "")


def is_ort_migraphx_available() -> bool:
    r = run_as_user(
        "python3 -c \""
        "import onnxruntime as ort; "
        "print(ort.get_available_providers()); "
        "assert 'MIGraphXExecutionProvider' in ort.get_available_providers()\"",
        capture=True,
        check=False,
    )
    return r.returncode == 0
