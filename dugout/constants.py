"""Fixed league rules, kept in one place so every module agrees on them."""

TEAM_SIZE = 11
MAX_CREDITS = 100
# The franchise limit (7) is MAX_FROM_ONE_FRANCHISE in rules.py, beside the rule that uses it.

# role code -> (minimum, maximum) players of that role in a team
ROLE_LIMITS = {
    "WK": (1, 2),
    "BAT": (3, 5),
    "AR": (1, 3),
    "BOWL": (3, 5),
}

VALID_ROLES = tuple(ROLE_LIMITS)
