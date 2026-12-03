# tiny-checkers-entry

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Elk-dev26/tiny-checkers-entry/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Elk-dev26/tiny-checkers-entry/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A 4KB Python checkers (English draughts) engine for make.fun's tiny-checkers-01-run-20261201 bounty ($250 in USDC). Bitboard alpha-beta with transposition table, killer + history move ordering, principal-variation search, and capture extension. Evaluation: material (man 100, king 200) + piece-square tables + mobility + a trade bonus that grows as pieces leave the board, plus a small quantized NNUE-style residual correction (4 hidden units, SWAR big-int arithmetic, trained on self-play outcomes). Fully deterministic: every move derives only from the position, the game's move history, and MAKEFUN_TRIAL_SEED. No wall-clock use, no randomness, no model calls, no network access. Standard library only. main.py is a compressed self-contained payload (the kit's makefun-compress/v1 stub around an LZMA stream) of the readable source in main_dev.py; all code ships inside this snapshot.

## v9 status (branch v9-nnue, Dec 3 2026)

v9 (this branch) does NOT beat the submitted v4 (practice mean Elo 1255.7). Two practice trials (grade-local, trial-0/1): v9 mean 1160 Elo [1181, 1138] vs v4 ~1268. A purely fitted linear eval screened even worse (1028). The NNUE correction improves offline log-loss on self-play data but loses in real play — weak self-play data does not transfer. Do NOT submit v9; v4 remains the final pick.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=q122nwyv&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
