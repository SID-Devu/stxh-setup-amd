"""Shell command helpers -- run(), run_as_user(), root checks."""

from __future__ import annotations

import os
import subprocess
import sys

from stxh_setup.logger import get_logger


def run(
    cmd: str,
    *,
    check: bool = True,
    capture: bool = False,
    timeout: int | None = None,
    cwd: str | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess | subprocess.CalledProcessError:
    """Run a shell command with logging."""
    log = get_logger()
    log.log(f"  CMD: {cmd}")
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            check=check,
            capture_output=capture,
            text=True,
            timeout=timeout,
            cwd=cwd,
            env=merged_env,
        )
        if capture and result.stdout:
            for line in result.stdout.strip().split("\n")[:20]:
                log.log(f"    OUT: {line}", also_print=False)
        return result
    except subprocess.CalledProcessError as exc:
        log.log(f"  FAILED (exit={exc.returncode}): {cmd}")
        if capture and exc.stdout:
            log.log(f"    STDOUT: {exc.stdout[:500]}", also_print=False)
        if capture and exc.stderr:
            log.log(f"    STDERR: {exc.stderr[:500]}", also_print=False)
        if check:
            raise
        return exc
    except subprocess.TimeoutExpired:
        log.log(f"  TIMEOUT ({timeout}s): {cmd}")
        raise


def check_root() -> None:
    """Exit immediately if not running as root."""
    if os.geteuid() != 0:
        print("ERROR: This command must be run with sudo.")
        print("Usage: sudo stxh-setup --all")
        sys.exit(1)


def get_real_user() -> str:
    """Return the non-root user who invoked sudo."""
    return os.environ.get("SUDO_USER", os.environ.get("USER", "root"))


def get_real_home() -> str:
    """Home directory of the real (non-root) user."""
    user = get_real_user()
    return "/root" if user == "root" else f"/home/{user}"


def run_as_user(cmd: str, **kwargs) -> subprocess.CompletedProcess:
    """Run *cmd* as the real (non-root) user."""
    user = get_real_user()
    escaped = (
        cmd.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("$", "\\$")
        .replace("`", "\\`")
    )
    return run(f'sudo -u {user} bash -c "{escaped}"', **kwargs)
