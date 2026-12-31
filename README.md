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
| The largest number factored by Shor's algorithm on a real machine is 21, with a circuit made for that number | [Martin-Lopez and others, 2012](https://arxiv.org/abs/1111.4147) |
| IBM aims at 200 logical qubits in 2029 | [IBM](https://www.ibm.com/quantum/blog/large-scale-ftqc) |
| The United Kingdom's target for the change to new locks is 2035 | [NCSC](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines) |
| Over a quarter of all websites use Cloudflare (31.4%) | [W3Techs](https://w3techs.com/technologies/details/cn-cloudflare) |

### How large a machine breaks RSA-2048?

Slide 25. Every row is an estimate on paper, and each stands on something that does not exist yet. Read in the papers
on 31 December 2026. A preprint is a paper for which arXiv names no journal, so no journal has vouched for it.

| Year | Who | Physical qubits | Time | The assumption that carries it | Source |
|---|---|---|---|---|---|
| 2019 | Gidney, Ekerå | 20,000,000 | 8 hours | A flat chip, each qubit wired to its neighbours, one error in 1,000 operations, a million rounds of error correction a second | [Quantum 5, 433](https://arxiv.org/abs/1905.09749) |
| 2021 | Gouzien, Sangouard | 13,436 | 177 days | Beside the small processor, a quantum memory with 28 million places that holds its contents for two hours | [Physical Review Letters 127, 140503](https://arxiv.org/abs/2103.06159) |
| 2025 | Gidney | under 1,000,000 | under a week | The machine of 2019; only the method is better | [preprint](https://arxiv.org/abs/2505.15917) |
| Feb 2026 | Webster and others | under 100,000 | a month | The same errors and speed, but qubits wired to others that are not their neighbours | [preprint](https://arxiv.org/abs/2602.11457) |
| Mar 2026 | Cain and others | 102,000 | 97 days | Atoms rearranged while the machine runs, 1,000 rounds a second, up to 1,160 costly steps at once. One after the other, 11,033 atoms are enough, but take 43,000 days: over a century | [preprint](https://arxiv.org/abs/2603.28627) |
| Oct 2026 | Pappalardo and others | 22,593 | 3.14 days | "Cat" qubits that never flip between 0 and 1, which means holding out for about 100 years. If they hold for an hour, about 45,000 are needed | [preprint](https://arxiv.org/abs/2610.37839) |

So the newest figure is not simply "the" figure: each row trades qubits against time and against a part that nobody has
built. More papers of 2026 lie between these rows: [381,000 qubits for 9.2 days](https://arxiv.org/abs/2604.06319)
(New Journal of Physics 28, 114501), and as preprints
[about 120,000 for a month](https://arxiv.org/abs/2609.21249) with wiring fixed on the chip and
[under a million for 2.7 days](https://arxiv.org/abs/2611.08907). The six designs above need about 1,400 error-corrected
qubits or more; a [preprint of December 2026](https://arxiv.org/abs/2612.28634) gets to about 1,200 with more steps.

To add a line, add it here and on slide 25: a test compares the two tables.

## Limits

The simulation is exact but tiny: it tracks every amplitude, so memory doubles
with each qubit. It shows how the algorithm works, not how big a real quantum
computer would need to be.
