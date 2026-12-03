from fractions import Fraction

SMALL_LIMIT = 12
BIG_LIMIT = 99


def pick_limit(rng):
    return rng.choice([SMALL_LIMIT, BIG_LIMIT])


def frac_sub_same_den(rng):
    limit = pick_limit(rng)
    while True:
        den = rng.randint(2, limit)
        num1 = rng.randint(1, den - 1)
        num2 = rng.randint(1, den - 1)
        if num1 >= num2:
            result = Fraction(num1 - num2, den)
            return f"{num1}/{den}-{num2}/{den}=", str(result)


def frac_sub_diff_den(rng):
    limit = pick_limit(rng)
    while True:
        den1 = rng.randint(2, limit)
        den2 = rng.randint(2, limit)
        num1 = rng.randint(1, den1 - 1)
        num2 = rng.randint(1, den2 - 1)
        first = Fraction(num1, den1)
        second = Fraction(num2, den2)
        if den1 != den2 and first > second:
            return f"{num1}/{den1}-{num2}/{den2}=", str(first - second)


def frac_sub_improper(rng):
    limit = pick_limit(rng)
    den1 = rng.randint(2, limit - 1)
    num1 = rng.randint(den1 + 1, min(2 * den1, limit))
    if rng.random() < 0.5:
        den2 = den1
    else:
        den2 = rng.randint(2, limit)
    num2 = rng.randint(1, den2 - 1)
    result = Fraction(num1, den1) - Fraction(num2, den2)
    return f"{num1}/{den1}-{num2}/{den2}=", str(result)


def frac_whole_minus_frac(rng):
    limit = pick_limit(rng)
    whole = rng.randint(1, limit)
    den = rng.randint(2, limit)
    num = rng.randint(1, den - 1)
    result = whole - Fraction(num, den)
    return f"{whole}-{num}/{den}=", str(result)


def mixed_minus_whole(rng):
    limit = pick_limit(rng)
    whole1 = rng.randint(1, limit)
    whole2 = rng.randint(1, whole1)
    den = rng.randint(2, limit)
    num = rng.randint(1, den - 1)
    result = whole1 + Fraction(num, den) - whole2
    return f"{whole1} {num}/{den}-{whole2}=", str(result)


def whole_minus_mixed(rng):
    limit = pick_limit(rng)
    whole1 = rng.randint(2, limit)
    whole2 = rng.randint(1, whole1 - 1)
    den = rng.randint(2, limit)
    num = rng.randint(1, den - 1)
    result = whole1 - whole2 - Fraction(num, den)
    return f"{whole1}-{whole2} {num}/{den}=", str(result)


def mixed_sub_noborrow(rng):
    limit = pick_limit(rng)
    while True:
        den = rng.randint(2, limit)
        whole1 = rng.randint(1, limit)
        whole2 = rng.randint(1, limit)
        num1 = rng.randint(1, den - 1)
        num2 = rng.randint(1, den - 1)
        same_numbers = whole1 == whole2 and num1 == num2
        if whole1 >= whole2 and num1 >= num2 and not same_numbers:
            first = whole1 + Fraction(num1, den)
            second = whole2 + Fraction(num2, den)
            return f"{whole1} {num1}/{den}-{whole2} {num2}/{den}=", str(first - second)


def mixed_sub_borrow(rng):
    limit = pick_limit(rng)
    while True:
        den = rng.randint(3, limit)
        whole1 = rng.randint(2, limit)
        whole2 = rng.randint(1, limit)
        num1 = rng.randint(1, den - 1)
        num2 = rng.randint(1, den - 1)
        if whole1 > whole2 and num1 < num2:
            first = whole1 + Fraction(num1, den)
            second = whole2 + Fraction(num2, den)
            return f"{whole1} {num1}/{den}-{whole2} {num2}/{den}=", str(first - second)


def mixed_sub_diff_den(rng):
    limit = pick_limit(rng)
    while True:
        den1 = rng.randint(2, limit)
        den2 = rng.randint(2, limit)
        whole1 = rng.randint(1, limit)
        whole2 = rng.randint(1, limit)
        num1 = rng.randint(1, den1 - 1)
        num2 = rng.randint(1, den2 - 1)
        first = whole1 + Fraction(num1, den1)
        second = whole2 + Fraction(num2, den2)
        if den1 != den2 and first > second:
            return f"{whole1} {num1}/{den1}-{whole2} {num2}/{den2}=", str(first - second)


def mixed_sub_improper(rng):
    limit = pick_limit(rng)
    while True:
        den = rng.randint(2, limit - 1)
        whole1 = rng.randint(1, limit)
        whole2 = rng.randint(1, limit)
        num2 = rng.randint(den + 1, min(2 * den - 1, limit))
        first = Fraction(whole1)
        first_text = f"{whole1}"
        if rng.random() < 0.75:
            num1 = rng.randint(1, den - 1)
            first = whole1 + Fraction(num1, den)
            first_text = f"{whole1} {num1}/{den}"
        second = whole2 + Fraction(num2, den)
        if first >= second:
            return f"{first_text}-{whole2} {num2}/{den}=", str(first - second)


FRACTION_TASKS = {
    "frac_sub_same_den": frac_sub_same_den,
    "frac_sub_diff_den": frac_sub_diff_den,
    "frac_sub_improper": frac_sub_improper,
    "frac_whole_minus_frac": frac_whole_minus_frac,
    "mixed_minus_whole": mixed_minus_whole,
    "whole_minus_mixed": whole_minus_mixed,
    "mixed_sub_noborrow": mixed_sub_noborrow,
    "mixed_sub_borrow": mixed_sub_borrow,
    "mixed_sub_diff_den": mixed_sub_diff_den,
    "mixed_sub_improper": mixed_sub_improper,
}
