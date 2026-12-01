# tiny-checkers-entry

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Elk-dev26/tiny-checkers-entry/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Elk-dev26/tiny-checkers-entry/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A 4KB Python checkers (English draughts) engine for make.fun's tiny-checkers-01-run-20261201 bounty ($250 in USDC). Bitboard alpha-beta with transposition table, killer + history move ordering, principal-variation search, late-move reduction, and capture extension. Move generation is a single pass with precomputed neighbour masks; the evaluation (material man 100, king 200, plus piece-square tables, mobility and a trade bonus that grows as pieces leave the board) uses combined value tables and mask-based mobility. The transposition table is keyed on a single integer, and its lookup runs before move generation so a cutoff skips generating moves. The engine searches to a fixed 24,000-node budget per move (iterative deepening; the depth cap adapts to the piece count, 16 normally, 20 at ten pieces or fewer, 24 at six or fewer, so sparse endgames are searched deeper at little cost). Fully deterministic: every move derives only from the position, the game's move history, and MAKEFUN_TRIAL_SEED. No wall-clock use, no randomness, no model calls, no network access. Standard library only. main.py is a compressed self-contained payload (the kit's makefun-compress/v1 stub around an LZMA stream) of the readable source in main_dev.py; all code ships inside this snapshot.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=q122nwyv&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
