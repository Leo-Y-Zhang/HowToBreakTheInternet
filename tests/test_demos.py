"""Tests of the demos, and of the sums inside the slides against the Python programs.

    python3 -m unittest discover -s tests

Standard library only. The tests of the slides also need Node; without it they are skipped,
except on GitHub, where a missing Node is a failure.
"""
import cmath, contextlib, io, json, os, random, shutil, subprocess, sys, tempfile, unittest
from fractions import Fraction
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "demos"))
sys.dont_write_bytecode = True
import make_challenge_number, quantum_shor_sim, shor_by_hand, toy_rsa

NODE = shutil.which("node")
SHOR = ("shor_by_hand.py", "quantum_shor_sim.py")


def run(program, *args, cwd=None):
    """Run a demo as on the stage. Returns its exit code and everything that it printed."""
    done = subprocess.run([sys.executable, str(ROOT / "demos" / program), *map(str, args)], cwd=cwd,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    return done.returncode, done.stdout.decode("utf-8", "replace")


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args)
    return result, out.getvalue()


def order(a, N):
    x, r = a % N, 1
    while x != 1:
        x, r = x * a % N, r + 1
    return r


class OnStage(unittest.TestCase):
    """Whatever the audience calls out, a program answers in words: no traceback, no false answer, no endless run."""

    def refused(self, program, *args):
        with self.subTest(program=program, args=str(args)[:40]):
            code, text = run(program, *args)
            self.assertNotIn("Traceback", text)
            self.assertEqual(code, 2, text)
            self.assertIn("error:", text)

    def test_numbers_that_cannot_be_used_are_refused_in_words(self):
        huge = "9" * 617
        for program in SHOR:
            for args in ([0], [1], [3], [-5], ["abc"], ["2.5"], [""], [huge], [15, 0], [15, 1], [15, 15], [15, 30],
                         [15, "abc"], [15, 7, 7]):
                self.refused(program, *args)
        for args in ([4, 6], [61, 61], [2, 3], [61], [-61, 53], ["abc"], [61, "abc"], [101, 113, 7], [huge, 53],
                     [7, 13]):
            self.refused("toy_rsa.py", *args)
        with tempfile.TemporaryDirectory() as folder:
            for args in ([0], [1], [2], [-4], ["abc"], [huge]):
                with self.subTest(args=str(args)[:40]):
                    code, text = run("make_challenge_number.py", *args, cwd=folder)
                    self.assertEqual((code, "Traceback" in text), (2, False), text)

    def test_a_prime_has_no_factors_and_both_programs_say_so(self):
        for program in SHOR:
            code, text = run(program, 13)
            self.assertEqual(code, 0)
            self.assertIn("No factors after 20 attempts", text)

    def test_every_split_is_a_true_one(self):
        random.seed(1)
        for N in range(4, 400):
            if toy_rsa.is_prime(N):
                continue
            for _ in range(3):
                a = random.randrange(2, N)
                result, _ = quiet(shor_by_hand.shor_classical, N, a)
                if result:
                    self.assertEqual(result[0] * result[1], N)
                    self.assertTrue(1 < result[0] < N, (N, a, result))

    def test_a_run_that_only_measured_badly_keeps_its_a(self):
        # y = 0 and y = 128 say nothing about 7 mod 15. That is bad luck with the measurement, not with a = 7.
        random.seed(3)
        for _ in range(20):
            result, text = quiet(quantum_shor_sim.shor, 15, 7)
            self.assertEqual(sorted(result), [3, 5])
            self.assertNotRegex(text, r": a = (?!7\b)\d")


class Physics(unittest.TestCase):
    def test_the_simulation_agrees_with_the_sum_written_out_by_hand(self):
        """The fast Fourier transform against its definition, one term at a time."""
        for a, N in ((7, 15), (2, 21)):
            probs, r = quantum_shor_sim.outcome_probabilities(a, N)
            Q = len(probs)
            self.assertEqual(r, order(a, N))
            self.assertAlmostEqual(sum(probs), 1, 9)
            for y in range(0, Q, 7):
                want = sum(abs(sum(cmath.exp(2j * cmath.pi * x * y / Q) for x in range(x0, Q, r))) ** 2
                           for x0 in range(r)) / Q ** 2
                self.assertAlmostEqual(probs[y], want, 9)

    def test_shor_fails_less_than_half_the_time(self):
        """maths-appendix.md, section 3: a random from 2 to N - 1, N odd and not a power of one prime."""
        for N in range(15, 400, 2):
            if sum(1 for p in range(3, N, 2) if N % p == 0 and toy_rsa.is_prime(p)) < 2:
                continue
            bad = 0
            for a in range(2, N):
                if gcd(a, N) == 1:
                    r = order(a, N)
                    bad += r % 2 == 1 or pow(a, r // 2, N) == N - 1
            self.assertLess(bad * 2, N - 2, N)


class Lock(unittest.TestCase):
    def test_the_padlock_does_not_open_itself(self):
        """The public key must never also be a private key. With 7 and 13 that cannot be had, so they are refused."""
        primes = [p for p in range(2, 80) if toy_rsa.is_prime(p)]
        for p in primes:
            for q in primes:
                if p < q and p * q > ord("O") and (p, q) != (7, 13):
                    (N, e), d = toy_rsa.make_keys(p, q)
                    locked = toy_rsa.encrypt_text("HELLO", (N, e))
                    self.assertEqual(toy_rsa.decrypt_blocks(locked, N, d), "HELLO", (p, q))
                    self.assertTrue(any(pow(pow(m, e, N), e, N) != m for m in range(N)), (p, q, e))

    def test_the_screen_and_the_slide_say_that_real_rsa_never_locks_single_letters(self):
        code, text = run("toy_rsa.py")
        self.assertEqual(code, 0)
        self.assertIn("Real RSA never locks letters one by one", text)
        self.assertIn("Real RSA never locks letters one by one", (ROOT / "slides.html").read_text(encoding="utf-8"))

    def test_the_prize_primes_do_not_come_from_an_ordinary_random_number(self):
        """Python's `random` repeats itself after the same seed. A secret must not."""
        drawn = []
        for _ in range(2):
            random.seed(2026)
            drawn.append(make_challenge_number.gen_prime(64))
        self.assertNotEqual(*drawn)

    def test_the_prize_number_has_two_different_primes_of_the_right_size(self):
        with tempfile.TemporaryDirectory() as folder:
            for bits in [8] * 25 + [64]:  # with 8 bits there are few primes, so an equal pair would soon turn up
                code, text = run("make_challenge_number.py", bits, cwd=folder)
                self.assertEqual(code, 0, text)
                N = int(Path(folder, "challenge_public.txt").read_text().split()[-1])
                p, q = (int(line.split("=")[1]) for line in
                        Path(folder, "challenge_secret.txt").read_text().splitlines()[:2])
                self.assertEqual(p * q, N)
                self.assertNotEqual(p, q)
                self.assertEqual(N.bit_length(), 2 * bits)
                self.assertTrue(toy_rsa.is_prime(p) if bits == 8 else pow(2, p - 1, p) == 1)
            self.assertNotIn(str(p), text)
            self.assertNotIn(str(q), text)


class Slides(unittest.TestCase):
    """The sums inside slides.html are written a second time, in JavaScript. They must be the same sums."""

    @classmethod
    def setUpClass(cls):
        if not NODE:
            if os.environ.get("CI"):
                raise RuntimeError("Node is missing, so the slides were not tested")
            raise unittest.SkipTest("needs Node")
        done = subprocess.run([NODE, str(ROOT / "tests" / "slide_sums.js")], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=60)
        if done.returncode:
            raise RuntimeError(done.stderr.decode("utf-8", "replace"))
        cls.js = json.loads(done.stdout.decode("utf-8"))

    def test_the_bars_on_slide_21_are_the_simulated_probabilities(self):
        for slide in self.js["outcomes"]:
            probs, r = quantum_shor_sim.outcome_probabilities(slide["a"], slide["N"])
            self.assertEqual((slide["Q"], slide["r"]), (len(probs), r))
            for y, (left, right) in enumerate(zip(slide["probs"], probs)):
                self.assertAlmostEqual(left, right, 9, (slide["a"], slide["N"], y))

    def test_the_fraction_step_finds_the_period_beside_every_spike(self):
        """The nearest whole number to k*Q/r must give k/r in lowest terms, in the slides and in the program."""
        for slide, found in zip(self.js["outcomes"], self.js["fractions"]):
            N, Q, r = slide["N"], slide["Q"], slide["r"]
            for k in range(r):
                y, want = round(Fraction(k * Q, r)), Fraction(k, r).denominator
                self.assertEqual(found[y], want, (N, k))
                self.assertEqual(quantum_shor_sim.period_from_fraction(y, Q, N).denominator, want, (N, k))

    def test_slide_18_and_shor_by_hand_find_the_same_factors(self):
        for a, N, r, found in self.js["factors"]:
            if r is None:
                self.assertGreater(gcd(a, N), 1)
                continue
            self.assertEqual(r, order(a, N))
            result, _ = quiet(shor_by_hand.shor_classical, N, a)
            self.assertEqual(found is None, result is None, (a, N))
            if result:
                self.assertEqual(sorted((found[0], N // found[0])), sorted(result), (a, N))

    def test_no_number_that_slide_18_accepts_can_freeze_the_deck(self):
        self.assertLessEqual(self.js["limit"], 1000000)
        self.assertEqual(self.js["slowest"], order(5, 999983))
        self.assertLess(self.js["milliseconds"], 2000)


if __name__ == "__main__":
    unittest.main()
