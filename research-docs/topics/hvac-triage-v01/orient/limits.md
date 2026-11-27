# limits — hvac-triage-v01

<!-- written by /orient; every claim tagged [settled] / [contested: …] / [unverified: …] (CLAIM-01); every number `<value> <unit> (scripts/<name>.py)` (CALC-01) -->

All bounds assume independent calls and a 95 % level (scripts/miss_rate_bounds.py); the derivation is what-is-known.md
section 4. Each reproduces by two routes, scipy's beta distribution and bisection on exact binomial sums. [settled:
every cross-check in scripts/miss_rate_bounds.py agrees]

## What a perfect score bounds (zero misses, one-sided upper bound)

| Calls | Who they are in v0.1 | Bound on the true miss rate |
| --- | --- | --- |
| 10 | group 2a or group 2b alone | 25.89 % (scripts/miss_rate_bounds.py) |
| 20 | tier 2 (2a + 2b) | 13.91 % (scripts/miss_rate_bounds.py) |
| 30 | group 1a, 1b or 3 alone | 9.50 % (scripts/miss_rate_bounds.py) |
| 60 | tier 1, the headline critical-miss number | 4.87 % (scripts/miss_rate_bounds.py) |
| 110 | the whole set (no metric pools it) | 2.69 % (scripts/miss_rate_bounds.py) |
| 299 | the project statement's design, v1.0 | 0.9969 % (scripts/miss_rate_bounds.py) |

- The brief's 9.5 %, 4.9 % and 0.997 % reproduce (scripts/miss_rate_bounds.py). [settled]
- 299 calls is the smallest count under 1 %; at 298 calls the bound is 1.0002 % (scripts/miss_rate_bounds.py). [settled]
- **Not in the brief:** a perfect urgent-pass score on group 2a's 10 calls bounds its failure rate only at 25.89 % (scripts/miss_rate_bounds.py),
  and the brief reports urgent pass per tier group. The report should state this bound next to any 2a or 2b result.
  [settled as arithmetic; whether to pool 2a and 2b for reporting is questions.md Q6]

## The brief's worked example
- 3 misses in 60 calls: 5.00 %, two-sided interval 1.04 % to 13.92 % (scripts/miss_rate_bounds.py); the brief's
  rounded interval reproduces (scripts/miss_rate_bounds.py). [settled]

## One-sided at zero, two-sided otherwise
- The brief reports a two-sided interval for any non-zero count and a one-sided bound for zero, both at 95 % (scripts/miss_rate_bounds.py).
  At zero the two-sided upper end would be wider: 5.96 % against 4.87 % for 60 calls (scripts/miss_rate_bounds.py),
  11.57 % against 9.50 % for 30 calls (scripts/miss_rate_bounds.py), 30.85 % against 25.89 % for 10 calls (scripts/miss_rate_bounds.py).
  [settled as arithmetic; the reporting choice is common practice, and the specification should name it so a reader
  comparing a zero result with a non-zero one knows the two intervals are built differently; questions.md Q5]

## Independence
- The bounds treat each call as independent. Calls drafted as variations of 40 seeds are not, so every bound above is
  optimistic, as the brief says. No correction is computed. [unverified: an effective-sample-size or seed-clustered
  bound would size it; questions.md Q6]

## Not computed yet (for the specification session)
- Nevil's hand-check workload under each reading of Q13, the precision of the judge agreement rate on a sample of 100,
  the bound per language, the seed-as-unit worst case and API cost per model: questions.md Q23. Each needs a choice the
  specification makes first (agent count, seed split, chosen providers). [unverified: not computed]

## Distances and times quoted by the sources
- PSE&G: leave and move at least 350 ft = 106.68 m away before calling (scripts/guidance_values.py). [settled]
- CPSC: an alarm that sounds again within 24 h = 86400 s (scripts/guidance_values.py) of re-entry calls for a qualified
  technician. [settled]
