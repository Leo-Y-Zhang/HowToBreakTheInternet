# How to Break the Internet

A lecture on quantum computing and RSA, given with a co-presenter in October 2026.
It explains how RSA keeps messages private, why factoring a large number is hard
for an ordinary computer, and what Shor's algorithm would change.

![Slide 21: the chance of each result after interference, for 2 mod 21. Six thin spikes stand at multiples of 1024/6. A measurement gave 171, so the period is 6 and 21 = 7 x 3.](docs/slide-21.webp)

*Slide 21 at work: the wrong answers cancel, six spikes stay, one measurement gives the period and the period gives the factors.*

## What's here

- `slides.html`: the deck, with the demos built in. Open it in a browser and use
  the arrow keys.
- `demos/`: four Python programs used live in the talk. Standard library only,
  Python 3.8 or newer.
  - `toy_rsa.py`: make a key from two small primes, lock a message, then break it
    by factoring, and see how fast trial division blows up.
  - `shor_by_hand.py`: the classical half of Shor's algorithm, step by step, on N = 15.
  - `quantum_shor_sim.py`: the quantum half, simulated amplitude by amplitude:
    superposition, modular exponentiation, the quantum Fourier transform, a
    measurement, then continued fractions.
  - `make_challenge_number.py`: makes a fresh 2048-bit RSA modulus for the
    audience challenge. It writes the secret primes to `challenge_secret.txt`,
    which git ignores.
- `maths-appendix.md`: the maths behind the slides.
- `tests/`: every number that a listener may call out gets an answer in words, and the sums inside the slides are
  compared with the Python programs, result by result.

```
cd demos
python3 shor_by_hand.py
python3 toy_rsa.py 101 113
python3 quantum_shor_sim.py
```

## Check it

```
python3 -m unittest discover -s tests
```

Standard library only. Comparing the slides also needs Node.

## The numbers that age

Looked up again on 31 December 2026, after the talk:

| On the slides | Source |
|---|---|
| RSA-2048 needs under 1,000,000 noisy qubits for less than a week; 20,000,000 for 8 hours was the figure of 2019 | [Gidney, 2025](https://arxiv.org/abs/2505.15917) |
| A design on paper that needs under 100,000, for about a month | [Webster and others, 2026](https://arxiv.org/abs/2602.11457) |
| The largest number factored by Shor's algorithm on a real machine is 21, with a circuit made for that number | [Martin-Lopez and others, 2012](https://arxiv.org/abs/1111.4147) |
| IBM aims at 200 logical qubits in 2029 | [IBM](https://www.ibm.com/quantum/blog/large-scale-ftqc) |
| The United Kingdom's target for the change to new locks is 2035 | [NCSC](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines) |
| Over a quarter of all websites use Cloudflare (31.4%) | [W3Techs](https://w3techs.com/technologies/details/cn-cloudflare) |

## Limits

The simulation is exact but tiny: it tracks every amplitude, so memory doubles
with each qubit. It shows how the algorithm works, not how big a real quantum
computer would need to be.
