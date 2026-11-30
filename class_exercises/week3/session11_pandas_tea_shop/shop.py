"""Session 11, slides 5-10: a tea shop's week as a pandas DataFrame.

    python shop.py
"""

import pandas as pd


def make_sales():
    """Slide 5: a DataFrame is a table with names on the columns."""
    return pd.DataFrame({
        "day": ["Mon", "Tue", "Wed", "Thu"],
        "branch": ["Model Town", "Model Town", "Johar Town", "Johar Town"],
        "cups": [240, 190, 310, 280],
    })


def first_look(df):
    """Slide 6: four ways to look at a table you have never seen."""
    print(df.head())
    print(df.shape)
    df.info()
    print(df.describe())


def column_is_an_array(sales):
    """Slide 7: a column is an array with a name on it."""
    print(sales["cups"].sum())    # 1020
    print(sales["cups"].max())    # 310
    print(sales["cups"] > 250)    # False False True True, with the row numbers


def picking_rows(sales):
    """Slide 8: pick rows with the same True/False question; & and brackets for two."""
    busy = sales[sales["cups"] > 250]
    print(busy)
    both = sales[(sales["cups"] > 250) & (sales["branch"] == "Johar Town")]
    print(both)
    sales = sales.copy()
    sales["rupees"] = sales["cups"] * 50
    print(sales)


def value_counts_demo():
    """Slide 10: value_counts, already sorted biggest first."""
    orders = pd.DataFrame({"item": ["chai", "paratha", "chai", "lassi", "chai", "paratha"]})
    print(orders["item"].value_counts())   # chai 3, paratha 2, lassi 1


if __name__ == "__main__":
    sales = make_sales()
    print(sales, end="\n\n")
    for step in (first_look, column_is_an_array, picking_rows):
        print(f"--- {step.__doc__.splitlines()[0]}")
        step(sales)
        print()
    print(f"--- {value_counts_demo.__doc__.splitlines()[0]}")
    value_counts_demo()
