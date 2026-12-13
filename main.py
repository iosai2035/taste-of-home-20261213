#!/usr/bin/env python3
"""Taste of Home: One Line, One Trick.

Writes one home recipe line -- a named dish plus the single trick that
makes it taste like home -- to /output/entry.txt (and stdout).

Selection is deterministic and auditable: every candidate is scored
0..10 on the judge's five criteria, in the judge's order, and the
weighted total decides. Run with --explain to see the ranking, or
--selftest to check the gate rules (UTF-8, one line, 1-200 chars).
"""

import argparse
import sys
from pathlib import Path

# Judge criteria, in order, with descending weights:
#   1. names a dish AND one trick
#   2. mouth-watering on the page (butter, crust, steam, sizzle, smell)
#   3. lands a smile (wry family detail growing out of the cooking)
#   4. trick is one concrete, doable move
#   5. sounds like a person at their own table, one natural utterance
WEIGHTS = (5, 4, 3, 2, 1)
CRITERIA = (
    "dish+trick",
    "mouth-watering",
    "smile",
    "concrete trick",
    "natural voice",
)

# Stock phrases that say nothing: any candidate containing one is
# disqualified before scoring, however warm it sounds.
BANNED_PHRASES = (
    "secret ingredient is love",
    "cook with love",
    "made with love",
    "just like grandma used to make",
    "tastes like home because",
    "a pinch of love",
    "sprinkle of love",
)

MIN_CHARS = 1
MAX_CHARS = 200
OUTPUT_PATH = Path("/output/entry.txt")

# (line, scores) -- scores are (dish+trick, mouth-watering, smile,
# concrete trick, natural voice), each 0..10, judged honestly against
# the field: specific beats general, one trick only, one breath.
CANDIDATES = [
    (
        "Dad's fried eggs: crack them into foaming brown butter and spoon "
        "it over till the whites lace and crisp — breakfast tastes like "
        "he knew things all along.",
        (10, 10, 9, 10, 9),
    ),
    (
        "Grandma's grilled cheese: spread mayo instead of butter and fry "
        "till the crust shatters — the first one is legally the cook's tax.",
        (10, 9, 10, 10, 9),
    ),
    (
        "Grandma's tomato soup: fry the tomato paste in olive oil till it "
        "darkens and smells sweet — nobody at home believes it came "
        "from a can.",
        (10, 9, 8, 10, 9),
    ),
    (
        "Mom's roast chicken: pat the skin bone-dry before it roasts so it "
        "crackles loud enough to summon everyone pretending not to hover.",
        (10, 9, 9, 9, 9),
    ),
    (
        "Mom's lemon rice: finish it off the heat with one squeeze of "
        "lemon melting into the steam — suddenly plain rice gets treated "
        "like company.",
        (10, 8, 9, 9, 9),
    ),
    (
        "Grandpa's pancakes: rest the batter ten minutes while the pan "
        "heats, so they puff tall enough to hide the burnt first one "
        "underneath.",
        (10, 8, 9, 10, 8),
    ),
    (
        "Mom's spaghetti: finish the pasta in the sauce with a splash of "
        "its starchy water, glossy enough that nobody asks where the "
        "meatballs went.",
        (10, 9, 7, 10, 8),
    ),
    (
        "Aunt Rosa's beans: drop in a parmesan rind and let it melt into "
        "the broth — the pot smells like someone's grandmother is "
        "supervising.",
        (10, 8, 8, 9, 8),
    ),
    (
        "Dad's burgers: press a thumb dimple in each patty so they stay "
        "flat and juicy instead of puffing into meatballs with ambitions.",
        (10, 8, 9, 10, 8),
    ),
    (
        "Grandma's mashed potatoes: warm the milk before it goes in, so "
        "the mash stays steaming and nobody's gravy has to do rescue work.",
        (10, 7, 8, 9, 8),
    ),
    (
        "Mom's curry: bloom the spices in hot oil for thirty seconds till "
        "the kitchen smells like a holiday nobody remembers booking.",
        (10, 9, 8, 10, 7),
    ),
    (
        "Grandma's meatloaf: grate the onion instead of chopping it, so "
        "every slice stays moist and the onion-haters at the table "
        "never find evidence.",
        (10, 7, 9, 9, 8),
    ),
    (
        "Dad's steak: rest it ten full minutes before slicing, long "
        "enough for everyone to pretend they weren't counting.",
        (10, 7, 9, 10, 8),
    ),
    (
        "Mom's mac and cheese: bake it in cast iron till the edges "
        "crackle — the corner piece ends all family diplomacy.",
        (10, 9, 8, 8, 8),
    ),
    (
        "Grandpa's soup: squeeze half a lemon in at the very end and "
        "watch tired vegetables remember they had plans tonight.",
        (10, 7, 8, 9, 8),
    ),
    (
        "Mom's scrambled eggs: pull them off the heat while still glossy, "
        "because carryover cooking has ended more breakfasts than alarms.",
        (10, 8, 8, 9, 7),
    ),
    (
        "Grandma's apple pie: toss the slices with a spoon of flour so "
        "the filling sets glossy instead of flooding the first slice "
        "like a confession.",
        (10, 8, 7, 9, 7),
    ),
    (
        "Dad's chili: deglaze the browned bits with a splash of coffee "
        "and scrape up every dark speck — that's the part the recipe "
        "card never wrote down.",
        (10, 8, 7, 10, 7),
    ),
]


def weighted_score(scores):
    """Weighted total for one candidate's five criterion scores."""
    return sum(weight * score for weight, score in zip(WEIGHTS, scores))


def is_banned(line):
    lowered = line.lower()
    return any(phrase in lowered for phrase in BANNED_PHRASES)


def is_valid(line):
    """Gate rules: one line, 1-200 characters, no banned stock phrase."""
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        return False
    if "\n" in line or "\r" in line:
        return False
    if is_banned(line):
        return False
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def ranked(candidates=CANDIDATES):
    """Valid candidates, best first.

    Order: weighted score descending, then shorter line, then earlier
    in the list -- fully deterministic, no randomness anywhere.
    """
    valid = [
        (index, line, scores)
        for index, (line, scores) in enumerate(candidates)
        if is_valid(line)
    ]
    valid.sort(key=lambda item: (-weighted_score(item[2]), len(item[1]), item[0]))
    return valid


def winner():
    """The single winning line."""
    return ranked()[0][1]


def explain():
    rows = ranked()
    print(f"{'#':>2}  {'score':>5}  {'chars':>5}  "
          f"{'criteria (judge order)':<23}  line")
    for place, (_index, line, scores) in enumerate(rows, start=1):
        breakdown = "/".join(str(score) for score in scores)
        print(f"{place:>2}  {weighted_score(scores):>5}  {len(line):>5}  "
              f"{breakdown:<23}  {line}")
    print()
    print("Weights (judge order): " + ", ".join(
        f"{name} x{weight}" for name, weight in zip(CRITERIA, WEIGHTS)
    ))
    _index, line, scores = rows[0]
    print(f"Winner ({weighted_score(scores)}/{sum(WEIGHTS) * 10}, "
          f"{len(line)} chars): {line}")


def selftest():
    assert len(CANDIDATES) >= 15, "need a wide field of candidates"
    for line, scores in CANDIDATES:
        assert len(scores) == len(WEIGHTS), line
        assert all(0 <= score <= 10 for score in scores), line
        assert is_valid(line), f"candidate fails the gate: {line!r}"
    win = winner()
    assert MIN_CHARS <= len(win) <= MAX_CHARS
    assert "\n" not in win
    assert not is_banned(win)
    # Deterministic: ranking twice gives the same winner.
    assert winner() == win
    # Banned stock lines and over-long lines are rejected.
    assert not is_valid("Soup: the secret ingredient is love.")
    assert not is_valid("x" * (MAX_CHARS + 1))
    assert not is_valid("two\nlines")
    assert not is_valid("")
    # Tie-break: equal scores prefer the shorter, then the earlier line.
    tied = [("bb dish: trick", (5, 5, 5, 5, 5)),
            ("a dish: trick", (5, 5, 5, 5, 5)),
            ("c dish: trick", (5, 5, 5, 5, 5))]
    assert ranked(tied)[0][1] == "a dish: trick"
    print(f"selftest OK: {len(CANDIDATES)} candidates, "
          f"winner {len(win)} chars, score "
          f"{weighted_score(ranked()[0][2])}/{sum(WEIGHTS) * 10}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--explain", action="store_true",
                        help="print the ranked table of all candidates")
    parser.add_argument("--selftest", action="store_true",
                        help="run assertions on the gate rules and ranking")
    args = parser.parse_args(argv)

    if args.selftest:
        selftest()
        return 0
    if args.explain:
        explain()
        return 0

    line = winner()
    print(line)
    try:
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(line + "\n", encoding="utf-8")
    except OSError:
        # Local runs may have no writable /output; the printed line
        # is still the entry, so never crash over the file.
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
