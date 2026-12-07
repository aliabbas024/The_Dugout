"""ali_dugout.main is dugout.main (see ali_dugout/__init__.py)."""
import sys

import dugout.main

if __name__ == "__main__":
    dugout.main.main()
else:
    sys.modules[__name__] = dugout.main
