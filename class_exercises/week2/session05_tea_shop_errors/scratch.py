"""Your turn 1: three lines that each fail in a different way.

    python scratch.py          all three, each one caught so the next can run
    python scratch.py 2        only the second, uncaught, to see the real traceback
"""

import sys


def missing_key():
    return {"chai": 80}["lassi"]


def divide_by_zero():
    return 10 / 0


def missing_file():
    return open("nothing.txt")


FAILURES = [missing_key, divide_by_zero, missing_file]

if len(sys.argv) > 1:
    FAILURES[int(sys.argv[1]) - 1]()          # no try: Python stops with a traceback
else:
    for fail in FAILURES:
        try:
            fail()
        except Exception as error:            # fine here: the point is to see each name
            print(f"{fail.__name__:15} -> {type(error).__name__}: {error}")
