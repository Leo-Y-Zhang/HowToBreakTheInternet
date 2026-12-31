#!/usr/bin/env python3
"""Shor's algorithm, the classical half, step by step.

Shows the "rhythm" (powers of a mod N), finds the period, and turns it into
factors using only remainders, powers and HCF. Run it live in a terminal:

    python3 shor_by_hand.py            # N=15, a=7 (the example in the talk)
    python3 shor_by_hand.py 21 2       # N=21, a=2
    python3 shor_by_hand.py 3977       # pick a at random, retry until it works
    python3 shor_by_hand.py 3977 --slow   # pause between steps for the stage

No dependencies. Python 3.8+.
"""
import argparse, time, random
from math import gcd

SLOW = False
BIGGEST = 10_000_000   # the walk below can take almost N steps; this is a second or two

def pause(t=0.8):
    if SLOW:
        time.sleep(t)

def say(msg=""):
    print(msg)
    pause(0.5)

def find_period(a, N, show=True):
    """Walk along a^x mod N until it comes back to 1. Returns the period r."""
    x, value = 1, a % N
    while value != 1:
        if show and x < 40:
            print(f"  {a}^{x:<3} mod {N} = {value}")
            pause(0.15)
        value = (value * a) % N
        x += 1
    if show and x > 40:
        print(f"  ... ({x - 40} more steps) ...")
    if show:
        print(f"  {a}^{x:<3} mod {N} = 1   <- back to 1")
    return x

def shor_classical(N, a):
    say(f"N = {N}, a = {a}")
    g = gcd(a, N)
    if g != 1:
        say(f"  Lucky: HCF({a}, {N}) = {g} is already a factor. {N} = {g} x {N // g}")
        return g, N // g
    say("Step 1: the rhythm. Keep multiplying by a and wrapping around mod N:")
    r = find_period(a, N)
    say(f"\nStep 2: the pattern repeats every {r} steps. Period r = {r}.")
    if r % 2:
        say(f"  r is odd. Unlucky; pick another a.")
        return None
    half = r // 2
    y = pow(a, half, N)
    say(f"\nStep 3: halve it: r/2 = {half}.  a^(r/2) mod N = {a}^{half} mod {N} = {y}")
    if y == N - 1:
        say(f"  {y} is N - 1, the unlucky case. Pick another a.")
        return None
    say(f"\nStep 4: look either side of {y}: {y - 1} and {y + 1}.")
    p, q = gcd(y - 1, N), gcd(y + 1, N)
    say(f"  HCF({y - 1}, {N}) = {p}")
    say(f"  HCF({y + 1}, {N}) = {q}")
    if 1 < p < N:
        say(f"\n  {N} = {p} x {N // p}")
        return p, N // p
    say("  Trivial factors. Pick another a.")
    return None

def whole_number(text):
    # A length limit first: Python takes long over, or refuses, numbers of thousands of digits.
    if not (text.isascii() and text.isdigit() and len(text) <= 1000):
        raise argparse.ArgumentTypeError("a whole number is needed, such as 15")
    return int(text)

def main():
    global SLOW
    parser = argparse.ArgumentParser(description="Shor's algorithm, the classical half, step by step.")
    parser.add_argument("N", nargs="?", type=whole_number, help="the number to factor (default 15)")
    parser.add_argument("a", nargs="?", type=whole_number, help="the number whose powers are taken (default: random)")
    parser.add_argument("--slow", action="store_true", help="pause between steps")
    given = parser.parse_args()
    SLOW = given.slow
    N = 15 if given.N is None else given.N
    a = 7 if given.N is None else given.a
    if N < 4:
        parser.error("N must be at least 4")
    if N > BIGGEST:
        parser.error(f"N is too big: finding the rhythm step by step takes up to N steps, so this stops at {BIGGEST:,}. "
                     "That wall is the point of the talk")
    if a is not None and not 1 < a < N:
        parser.error(f"a must lie between 2 and N - 1, here {N - 1}")
    for tries in range(1, 21):
        aa = a if a is not None else random.randrange(2, N - 1)
        print("=" * 60)
        result = shor_classical(N, aa)
        if result:
            print("=" * 60)
            print(f"Factored {N} = {result[0]} x {result[1]} after {tries} attempt(s).")
            print("The quantum computer's only job was step 1-2: finding the period.")
            return
        if a is not None:
            print("Retry with a different a (run again without specifying a).")
            return
    print(f"No factors after {tries} attempts: {N} is almost certainly prime, or a power of a prime.")

if __name__ == "__main__":
    main()
