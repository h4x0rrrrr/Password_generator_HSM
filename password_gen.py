#!/usr/bin/env python3
"""
gen_wordlist.py - Generate a mutated password wordlist from a base password
and a list of usernames/names. Intended for authorized password-strength
auditing (e.g. testing your own accounts, or an engagement you're
authorized to test).

Usage:
    python3 gen_wordlist.py
    python3 gen_wordlist.py -o custom_output.txt
"""

import itertools
import re

# ---------------------------------------------------------------------------
# CONFIG - edit these as needed
# ---------------------------------------------------------------------------

BASE_PASSWORD = "NewUser2024!"
NAMES = ["alfonso", "roger"]

OUTPUT_FILE = "wordlist.txt"

# Years to swap in wherever a 4-digit year is found (or appended to names)
# Keep this short - it's the single biggest multiplier on list size.
YEARS = ["2023", "2024", "2025", "2026"]
# 2-digit short forms too
SHORT_YEARS = [y[2:] for y in YEARS]

# Common leet substitutions - ONE preferred swap per letter (not multiple
# options) keeps the list to realistic human habits instead of every
# mathematically possible combination.
LEET_MAP = {
    "a": "4",
    "e": "3",
    "i": "1",
    "o": "0",
    "s": "5",
}

# Common suffixes/prefixes people append to passwords
COMMON_SUFFIXES = ["", "!", "1", "123"]
COMMON_SEPARATORS = ["", "_"]

# Max leet substitutions applied at once per word (1 = swap one letter at a
# time, which mirrors how people actually tweak passwords)
MAX_LEET_SUBS = 1

YEAR_RE = re.compile(r"(19|20)\d{2}")


# ---------------------------------------------------------------------------
# MUTATION HELPERS
# ---------------------------------------------------------------------------

def case_variants(word):
    """Generate common casing variants of a word."""
    variants = set()
    variants.add(word)
    variants.add(word.lower())
    variants.add(word.upper())
    variants.add(word.capitalize())
    # Toggle-case (e.g. NeWuSeR)
    variants.add("".join(
        c.upper() if i % 2 == 0 else c.lower()
        for i, c in enumerate(word)
    ))
    variants.add("".join(
        c.lower() if i % 2 == 0 else c.upper()
        for i, c in enumerate(word)
    ))
    return variants


def year_variants(word):
    """If word contains a year, swap in every configured year (full + short)."""
    variants = {word}
    match = YEAR_RE.search(word)
    if match:
        for y in YEARS + SHORT_YEARS:
            variants.add(word[:match.start()] + y + word[match.end():])
    return variants


def leet_variants(word, max_subs=MAX_LEET_SUBS):
    """Generate limited leetspeak variants: swap up to max_subs letters at
    once, one preferred substitute per letter (e.g. just 'a'->'4', not every
    possible symbol). Also includes the "swap all eligible letters" version,
    since that's a very common habit (e.g. NewUser2024! -> N3wUs3r2024!)."""
    positions = [i for i, c in enumerate(word.lower()) if c in LEET_MAP]
    variants = {word}
    if not positions:
        return variants

    for r in range(1, min(max_subs, len(positions)) + 1):
        for combo in itertools.combinations(positions, r):
            chars = list(word)
            for pos in combo:
                chars[pos] = LEET_MAP[word[pos].lower()]
            variants.add("".join(chars))

    # Always include the "swap every eligible letter" variant too
    chars = list(word)
    for pos in positions:
        chars[pos] = LEET_MAP[word[pos].lower()]
    variants.add("".join(chars))

    return variants


def add_suffixes(word):
    variants = set()
    for suf in COMMON_SUFFIXES:
        variants.add(word + suf)
    return variants


def strip_symbols(word):
    """Version of word with trailing/leading symbols removed, for re-combining."""
    return re.sub(r"[^A-Za-z0-9]+$", "", word)


# ---------------------------------------------------------------------------
# BASE PASSWORD MUTATIONS
# ---------------------------------------------------------------------------

def mutate_base_password(password):
    base_variants = set()

    # 1. Case variants (lower/UPPER/Capitalized/toggle)
    base_variants |= case_variants(password)

    # 2. Year variants on each case variant
    year_expanded = set()
    for v in base_variants:
        year_expanded |= year_variants(v)
    base_variants |= year_expanded

    # 3. Leet variants on each (capped substitutions, see MAX_LEET_SUBS)
    leet_expanded = set()
    for v in base_variants:
        leet_expanded |= leet_variants(v)
    base_variants |= leet_expanded

    # 4. Suffixes only applied to the ORIGINAL password and its case variants
    #    (not to every leet/year combo - that's what caused the blowup)
    results = set(base_variants)
    for v in case_variants(password):
        results |= add_suffixes(v)

    return results


# ---------------------------------------------------------------------------
# USERNAME-BASED MUTATIONS
# ---------------------------------------------------------------------------

def mutate_username(name):
    results = set()
    # Only the most common casings: lower, Capitalized, UPPER
    name_cases = {name.lower(), name.capitalize(), name.upper()}

    for n in name_cases:
        # name + year (no separator variants to cut volume)
        for y in YEARS + SHORT_YEARS:
            results |= add_suffixes(f"{n}{y}")

        # name alone with suffixes
        results |= add_suffixes(n)

        # one leet variant of the name (swap-all), + suffixes/years
        leet_n = next(iter(leet_variants(n, max_subs=MAX_LEET_SUBS)
                            - {n}), None)
        if leet_n:
            results |= add_suffixes(leet_n)

    return results


def mutate_name_password_combo(name, password):
    """Combine username with the base password, e.g. alfonsoNewUser2024!
    Kept to just the two most natural casings to avoid blowup."""
    results = set()
    name_cases = [name.lower(), name.capitalize()]
    pw_forms = [password]

    for n in name_cases:
        for p in pw_forms:
            results.add(f"{n}{p}")
            results.add(f"{p}{n}")
    return results


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def generate_wordlist(base_password, names):
    all_words = set()

    # Base password mutations
    all_words |= mutate_base_password(base_password)

    # Per-username mutations
    for name in names:
        all_words |= mutate_username(name)
        all_words |= mutate_name_password_combo(name, base_password)

    return all_words


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate a mutated password wordlist.")
    parser.add_argument("-o", "--output", default=OUTPUT_FILE, help="Output file path")
    parser.add_argument("-p", "--password", default=BASE_PASSWORD, help="Base password")
    parser.add_argument("-u", "--usernames", nargs="*", default=NAMES, help="Usernames to include")
    args = parser.parse_args()

    words = generate_wordlist(args.password, args.usernames)
    sorted_words = sorted(words, key=lambda w: (len(w), w))

    with open(args.output, "w", encoding="utf-8") as f:
        for w in sorted_words:
            f.write(w + "\n")

    print(f"Generated {len(sorted_words)} unique entries -> {args.output}")


if __name__ == "__main__":
    main()
