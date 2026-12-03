"""dugout.season is ali_dugout.season (see dugout/__init__.py).

    python -m dugout.season
"""

import sys

import ali_dugout.season

if __name__ == "__main__":
    ali_dugout.season.main()
else:
    sys.modules[__name__] = ali_dugout.season
