from fractions import Fraction

from tasks.generate import write_rows

TATSUOKA_ITEMS = [
    ("5/3-3/4=", "frac_sub_improper"),
    ("3/4-3/8=", "frac_sub_diff_den"),
    ("5/6-1/9=", "frac_sub_diff_den"),
    ("3 1/2-2 3/2=", "mixed_sub_improper"),
    ("4 3/5-3 4/10=", "mixed_sub_diff_den"),
    ("6/7-4/7=", "frac_sub_same_den"),
    ("3-2 1/5=", "whole_minus_mixed"),
    ("2/3-2/3=", "frac_sub_same_den"),
    ("3 7/8-2=", "mixed_minus_whole"),
    ("4 4/12-2 7/12=", "mixed_sub_borrow"),
    ("4 1/3-2 4/3=", "mixed_sub_improper"),
    ("11/8-1/8=", "frac_sub_improper"),
    ("3 3/8-2 5/6=", "mixed_sub_diff_den"),
    ("3 4/5-3 2/5=", "mixed_sub_noborrow"),
    ("2-1/3=", "frac_whole_minus_frac"),
    ("4 5/7-1 4/7=", "mixed_sub_noborrow"),
    ("7 3/5-2 4/5=", "mixed_sub_borrow"),
    ("4 1/10-2 8/10=", "mixed_sub_borrow"),
    ("4-1 4/3=", "mixed_sub_improper"),
    ("4 1/3-1 5/3=", "mixed_sub_improper"),
]


def tatsuoka_expressions():
    return {expression for expression, _ in TATSUOKA_ITEMS}


def parse_number(text):
    total = Fraction(0)
    for part in text.split():
        total += Fraction(part)
    return total


def solve_expression(expression):
    left, right = expression[:-1].split("-", 1)
    return parse_number(left) - parse_number(right)


def build_item_rows():
    rows = []
    for number, (expression, type_name) in enumerate(TATSUOKA_ITEMS, start=1):
        rows.append({
            "item": number,
            "expression": expression,
            "answer": str(solve_expression(expression)),
            "type": type_name,
        })
    return rows


def write_tatsuoka_items(path):
    rows = build_item_rows()
    write_rows(rows, path, list(rows[0]))
    return rows
