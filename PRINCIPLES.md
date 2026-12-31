# Principles
Checked: 2026-12-31

One page for the next person who changes this code, and for anyone asked to explain it.

## Product principles
- A lecture that a listener can check: every step of the talk is also a small program that prints its numbers.
- It breaks only toy keys that it has made itself. No program here can open a real message.
- The quantum computer is simulated. The simulation is exact and tiny, and it says nothing about how large a real one
  would have to be.
- It runs on any laptop with Python 3.8 and a browser, without a network and without installing anything.
- Left out on purpose: a cipher for real use, speed, and the new methods that are meant to replace RSA.

## Design principles
- One idea for each program: the lock, the part of Shor's method for paper, the quantum part, the prize number,
  `demos/README.md`.
- The simulation writes out every amplitude and then draws one result by chance, as a real machine would. No answer is
  looked up, `demos/quantum_shor_sim.py`.
- A program that finds nothing says so and stops after 20 tries, `demos/shor_by_hand.py` and `demos/quantum_shor_sim.py`.
- The prize primes come from the computer's own source of secrets and never appear on the screen,
  `demos/make_challenge_number.py`.
- The slides are one file that loads nothing from outside, `slides.html`.

## Threat model
Worth protecting: the listener, who believes what is on the screen, and the prize number, which is worth nothing once
its primes are known. Left out on purpose: an attack on the toy keys, because breaking them is the lecture.

| What could go wrong | What stops it | Proof |
| :-- | :-- | :-- |
| The simulation has a mistake and still finds the factors, because a wrong result is only tried again, so the talk shows wrong physics | For 7 and 15 only four results are possible, a quarter each, and the program must print one of them with that share | `.github/workflows/demos.yml::probability 0\.250` |
| The lock and the attack do not fit together, and the "broken" message is not the one that was locked | The attack must read HELLO, with the usual primes and with two others | `.github/workflows/demos.yml::check "reads the message: +'HELLO'" toy_rsa.py 101 113` |
| The toy lock opens itself: with 5 and 17 the usual e = 17 changed no letter at all, and with 2 and 73 the public key was the private key too | Another e is taken, and primes for which there is none are refused | `tests/test_demos.py::test_the_padlock_does_not_open_itself` |
| A listener calls out a prime, 0, a word or a number of 617 digits, and the program crashes, runs for ever on stage or invents an answer | A prime gets "no factors" after 20 tries. What cannot be used is refused in one line. Slide 18 stops at a million: ten digits froze the whole deck for more than a minute. The test types such numbers into the page's own script and gives it two seconds | `tests/test_demos.py::class OnStage`, `tests/test_demos.py::test_no_number_that_slide_18_accepts_can_freeze_the_deck` |
| The prize number comes out shorter than the slide says | It is made six times, and must have 617 digits and 2048 bits each time | `.github/workflows/demos.yml::617 digits \(2048 bits\)` |
| The file with the secret primes is put into the public repository together with the rest | Git is told to leave it out, and the file itself says so | `.gitignore::challenge_secret.txt` |
| The primes are drawn from an ordinary random number, which can be guessed, and the prize is no longer hard | The same seed must not give the same prime twice. With the ordinary source put in, the test fails | `tests/test_demos.py::test_the_prize_primes_do_not_come_from_an_ordinary_random_number` |
| The demos inside the slides are written a second time in another language and count differently from the programs | The sums of the slides stand in one block that never touches the screen. The test runs that block and compares every probability, every period and both factors with the programs. It also runs the script of slides 18 and 21 and works out again every sum that they print | `tests/test_demos.py::class Slides` |
| A listener takes the toy lock for a real one. It locks each letter alone, so two equal letters look the same and anybody can count them | The program and the slide both say that real RSA never does this | `tests/test_demos.py::test_the_screen_and_the_slide_say_that_real_rsa_never_locks_single_letters` |
| One estimate of the size of the machine is shown as the last word, while others need far fewer qubits on other terms | Slide 25 shows six estimates side by side, each with its year and with what it takes for granted. `README.md` has the same table with the papers, and the gap in the sentence below is worked out from the table | `tests/test_demos.py::class Estimates` |
| The table of estimates is out of date at the next talk. It happened once: the figure of 2025 had three rivals by the end of 2026 | The year stands beside each number, and `README.md` gives the day of the last look | OPEN: look for new papers before every talk |
