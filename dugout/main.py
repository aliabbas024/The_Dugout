"""dugout.main is ali_dugout.main (see dugout/__init__.py).

    python -m dugout.main
"""

import sys

import ali_dugout.main

if __name__ == "__main__":
    ali_dugout.main.main()
else:
    sys.modules[__name__] = ali_dugout.main
