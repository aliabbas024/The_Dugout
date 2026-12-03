"""dugout.report is ali_dugout.report (see dugout/__init__.py).

    python -m dugout.report
"""

import sys

import ali_dugout.report

if __name__ == "__main__":
    ali_dugout.report.main()
else:
    sys.modules[__name__] = ali_dugout.report
