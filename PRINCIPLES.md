# Principles
Checked: 2026-12-25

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
- A program that finds nothing says so and stops after 20 tries, `demos/shor_by_hand.py`.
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
| A prime number is given, there is nothing to find, and the program runs for ever on stage or invents an answer | It must say that it found no factors after 20 tries | `.github/workflows/demos.yml::^No factors after 20 attempts` |
| The prize number comes out shorter than the slide says | It is made six times, and must have 617 digits and 2048 bits each time | `.github/workflows/demos.yml::617 digits \(2048 bits\)` |
| The file with the secret primes is put into the public repository together with the rest | Git is told to leave it out, and the file itself says so | `.gitignore::challenge_secret.txt` |
| The primes are drawn from an ordinary random number, which can be guessed, and the prize is no longer hard | The program uses the right source today. With the ordinary one put in, all checks stayed green | OPEN: a check that the program draws its primes only from `secrets` |
| The demos inside the slides are written a second time in another language and count differently from the programs | Nothing. A wrong sum put into the slides left all checks green | OPEN: run the counting part of the slides in a test, against the numbers of the programs |
| A listener takes the toy lock for a real one. It locks each letter alone, so two equal letters look the same and anybody can count them | Nothing in the program says so | OPEN: one line on the screen and on the slide that real RSA never works letter by letter |
| The slide on how large a machine is needed (about 1,000,000 qubits, 2025) is out of date at the next talk | The year stands beside the number | OPEN: look the number up again before every talk |
