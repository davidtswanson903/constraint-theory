<!-- GENERATED from the paper's sources; edit those, not this file. -->
# Crossings and rates on the three-point course

The course a, b, c of the paper's Appendix A, over its two steps: every partition of its states, from the head down,
with the steps that cross it and its rate. Each is a value computed over the library in `lattice/` by
`src/ct/values.py`, and `crossings_table` in `tables/__init__.py` renders the table.

Each partition of the states of the course a, b, c, with its crossings and its rate, the crossings per step.

| Partition | Crossings | Rate |
| --- | ---: | ---: |
| {abc} | 0 | 0 |
| {a \| bc} | 1 | 1/2 |
| {ab \| c} | 1 | 1/2 |
| {ac \| b} | 2 | 1 |
| {a \| b \| c} | 2 | 1 |


## The two lines' checking counts

On the speeds of section 2, up to 100, the line at 55 and the line at 65 check each other
only on pairs that straddle the band between them. The line at 65 checks the line at 55 on
350 pairs, and the line at 55 checks the line at 65 on 560.
Each count is computed over the lattice as the pairs one grain merges and the other separates (`checking_values`
in `src/ct/values.py`).
