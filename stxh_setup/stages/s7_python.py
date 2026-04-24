"""Stage 7: Python dependencies."""

from __future__ import annotations

import os
import pathlib
import sys

from stxh_setup.config import BASHRC_BLOCK, PEP668_MARKER, SEP
from stxh_setup.logger import get_logger
from stxh_setup.runner import get_real_home, get_real_user, run, run_as_user


def _pip_install(packages: list[str] | str, extra_args: str = "") -> None:
    pkg_str = " ".join(packages) if isinstance(packages, list) else packages
    run_as_user(f"pip install {extra_args} {pkg_str}")


def stage_7() -> None:
    log = get_logger()
    log.log(f"\n{SEP}")
    log.log("  STAGE 7: Python Dependencies")
    log.log(SEP)

    user = get_real_user()

    if os.path.exists(PEP668_MARKER):
        log.log("  Removing PEP 668 externally-managed marker...")
        os.remove(PEP668_MARKER)

    log.log("  Upgrading pip...")
    _pip_install("pip setuptools wheel", "--upgrade")

    log.log("  Installing core ML packages...")
    _pip_install([
        "numpy==2.4.4", "onnx==1.20.1", "onnxsim==0.6.2", "protobuf",
        "transformers==5.3.0", "accelerate==1.13.0", "optimum==2.1.0",
        "safetensors", "tokenizers", "huggingface_hub",
        "pillow", "opencv-python", "opencv-python-headless",
        "psutil", "pydantic",
    ])

    log.log("  Installing PyTorch with ROCm...")
    _pip_install(
        "torch==2.9.1+rocm6.3 torchvision==0.24.1+rocm6.3 torchaudio==2.9.1+rocm6.3",
        "--index-url https://download.pytorch.org/whl/rocm6.3",
    )

    log.log("  Installing JAX with ROCm...")
    _pip_install([
        "jax==0.7.1", "jaxlib==0.7.1",
        "jax-rocm7-plugin==0.7.1", "jax-rocm7-pjrt==0.7.1",
    ])

    log.log("  Installing domain-specific packages...")
    _pip_install([
        "easyocr==1.7.2",
        "efficientnet-pytorch==0.7.1",
        "timm>=1.0.17",
        "ultralytics==8.4.21",
        "diffusers==0.35.2",
        "einops==0.8.2",
        "sentencepiece",
        "librosa", "soundfile",
        "scikit-learn", "scikit-image",
        "matplotlib", "pandas",
        "open_clip_torch==3.3.0",
    ])

    log.log("  Installing TTS packages...")
    _pip_install(["coqui-tts==0.27.5"])

    log.log("  Installing robotics packages...")
    _pip_install(["lerobot==0.5.0"])

    log.log("  Installing TensorFlow + tf2onnx...")
    _pip_install(["tensorflow==2.20.0", "tf2onnx==1.17.0"])

    log.log("  Installing JAX ecosystem...")
    _pip_install([
        "flax==0.12.5", "optax==0.2.6", "chex==0.1.91",
        "orbax-checkpoint", "gymnasium",
        "draccus", "wandb",
    ])

    log.log("  Setting up environment in ~/.bashrc...")
    home = get_real_home()
    bashrc = os.path.join(home, ".bashrc")
    bashrc_text = pathlib.Path(bashrc).read_text() if os.path.exists(bashrc) else ""
    if "R1 Models Environment" not in bashrc_text:
        with open(bashrc, "a") as f:
            f.write(BASHRC_BLOCK)
        run(f"chown {user}:{user} {bashrc}")
        log.log("  Added R1 env vars to ~/.bashrc")
    else:
        log.log("  R1 env vars already in ~/.bashrc")

    r = run_as_user("python3 -c 'import torch; print(torch.__version__)'", capture=True, check=False)
    log.log(f"  PyTorch: {(r.stdout or 'NOT FOUND').strip()}")
    r = run_as_user("python3 -c 'import jax; print(jax.__version__)'", capture=True, check=False)
    log.log(f"  JAX: {(r.stdout or 'NOT FOUND').strip()}")
    r = run_as_user("python3 -c 'import transformers; print(transformers.__version__)'", capture=True, check=False)
    log.log(f"  Transformers: {(r.stdout or 'NOT FOUND').strip()}")
    log.log("  Stage 7 COMPLETE")
