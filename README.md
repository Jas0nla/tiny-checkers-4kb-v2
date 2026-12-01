# tiny-checkers-4kb-v2

A checkers engine in 4,087 bytes of Python (standard library only) for
make.fun's tiny-checkers-01: 8x8 English draughts over the env at
MAKEFUN_ENV_URL.

Design: alpha-beta search with a transposition table, capture
quiescence and iterative deepening under a fixed node budget (3,200-4,500
nodes a move, 8,000 in the endgame) — never a clock, no randomness,
so replays match. Evaluation mirrors the house tables: man 100,
king 130, advancement/centre/edge/back-rank piece-square terms,
king centrality, and a material trade term that grows as pieces
come off.
