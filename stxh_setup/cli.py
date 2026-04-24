"""CLI entry point -- mirrors the original setup_strixhalo.py interface."""

from __future__ import annotations

import argparse
import datetime
import os
import sys

from stxh_setup import __version__
from stxh_setup.config import SEP
from stxh_setup.logger import init_logger
from stxh_setup.runner import check_root, get_real_home, get_real_user, run

BANNER = (
    "\n"
    "  ┌──────────────────────────────────────────────┐\n"
    "  │  stxh-setup — Strix Halo APU Setup  v{ver:<7s}│\n"
    "  │  ROCm + MIGraphX + Custom ORT + 23 AI Models │\n"
    "  └──────────────────────────────────────────────┘\n"
).format(ver=__version__)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Strix Halo APU -- Automated Setup",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  sudo stxh-setup --all              # Full setup (stages 1-8)\n"
            "  sudo stxh-setup --stage 3          # Run only ROCm stage\n"
            "  sudo stxh-setup --from-stage 5     # Resume from stage 5\n"
            "  sudo stxh-setup --verify           # Verify installation\n"
            "  sudo stxh-setup --status           # Print system status\n"
        ),
    )
    parser.add_argument("--all", action="store_true", help="Run all stages (1-8)")
    parser.add_argument("--stage", type=int, help="Run a specific stage (1-8)")
    parser.add_argument("--from-stage", type=int, help="Run from stage N onwards")
    parser.add_argument("--verify", action="store_true", help="Run verification only")
    parser.add_argument("--status", action="store_true", help="Print system status")
    parser.add_argument("--skip-copy", action="store_true", help="Skip network copy (stage 2)")
    parser.add_argument("--skip-ort-build", action="store_true", help="Skip ORT build (stage 8)")
    parser.add_argument("--no-reboot", action="store_true", help="Do not prompt for reboot")
    parser.add_argument("--version", action="version", version=f"stxh-setup {__version__}")

    args = parser.parse_args()

    if not any([args.all, args.stage, args.from_stage, args.verify, args.status]):
        print(BANNER)
        parser.print_help()
        print("\nExample: sudo stxh-setup --all")
        return 0

    check_root()

    logger = init_logger()
    logger.log(BANNER.strip())
    logger.log(SEP)
    logger.log(f"  Date:     {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.log(f"  User:     {get_real_user()}")
    logger.log(f"  Home:     {get_real_home()}")
    logger.log(f"  Kernel:   {os.uname().release}")
    logger.log(f"  Log:      {logger.log_path}")
    logger.log(SEP)

    from stxh_setup.stages import STAGES
    from stxh_setup.verify import print_status, verify

    # ── Status only ──────────────────────────────────────────────────
    if args.status:
        print_status()
        logger.close()
        return 0

    # ── Verify only ──────────────────────────────────────────────────
    if args.verify:
        print_status()
        ok = verify()
        logger.close()
        return 0 if ok else 1

    # ── Single stage ─────────────────────────────────────────────────
    print_status()

    if args.stage:
        if args.stage in STAGES:
            STAGES[args.stage]()
        else:
            logger.log(f"  Invalid stage: {args.stage}. Valid: 1-8")
        logger.close()
        return 0

    # ── Full run or --from-stage ─────────────────────────────────────
    start_stage = args.from_stage if args.from_stage else 1
    needs_reboot = False

    for s in range(start_stage, 9):
        if s == 2 and args.skip_copy:
            logger.log("\n  Skipping Stage 2 (--skip-copy)")
            continue
        if s == 8 and args.skip_ort_build:
            logger.log("\n  Skipping Stage 8 (--skip-ort-build)")
            continue

        try:
            STAGES[s]()
        except Exception as exc:
            logger.log(f"\n  STAGE {s} FAILED: {exc}")
            logger.log(f"  Fix the issue and re-run: sudo stxh-setup --from-stage {s}")
            logger.close()
            return 1

        if s in (3, 6):
            needs_reboot = True

    print_status()

    if needs_reboot and not args.no_reboot:
        logger.log(f"\n{SEP}")
        logger.log("  REBOOT REQUIRED")
        logger.log("  Stages 3 (ROCm) and/or 6 (GRUB) need a reboot to take effect.")
        logger.log("  After reboot, run verification:")
        logger.log("    sudo stxh-setup --verify")
        logger.log(SEP)
        answer = input("\n  Reboot now? [y/N]: ").strip().lower()
        if answer == "y":
            logger.close()
            run("reboot")
            return 0

    logger.log(f"\n{SEP}")
    logger.log("  SETUP COMPLETE")
    logger.log(f"  Log saved to: {logger.log_path}")
    logger.log("")
    logger.log("  Next steps:")
    logger.log("    1. Reboot if prompted above")
    logger.log("    2. Run verification: sudo stxh-setup --verify")
    logger.log("    3. Or run directly:")
    logger.log("       cd ~/R1models")
    logger.log("       export HSA_XNACK=1")
    logger.log("       export no_system_mem_limit=Y")
    logger.log('       export MIGRAPHX_GPU_HIP_FLAGS="-ftemplate-depth=2048 '
                '-Wno-error=stack-exhausted -Wno-stack-exhausted"')
    logger.log("       export MIGRAPHX_GPU_COMPILE_PARALLEL=1")
    logger.log("       python3 inference.py --ep migraphx --warmup 1 --runs 1")
    logger.log(SEP)

    logger.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
