"""ali_dugout.season is dugout.season (see ali_dugout/__init__.py)."""
import sys

import dugout.season

if __name__ == "__main__":
    dugout.season.main()
else:
    sys.modules[__name__] = dugout.season
