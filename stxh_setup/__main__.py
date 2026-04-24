"""Allow running as: sudo python3 -m stxh_setup --all"""

import sys

from stxh_setup.cli import main

sys.exit(main())
