"""ali_dugout.report is dugout.report (see ali_dugout/__init__.py)."""
import sys

import dugout.report

if __name__ == "__main__":
    dugout.report.main()
else:
    sys.modules[__name__] = dugout.report
