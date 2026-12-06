# Adversarial Game: TIC TAC TOE 

An adversarial search and Monte Carlo Tree Search (MCTS) study for **TIC TAC TOE game** — covering both classical **3x3 (`win_length = 3`)** and **10x10 5-in-a-row / Gomoku (`win_length = 5`)**.

The project implements and benchmarks:
1. **Minimax** and **Alpha-Beta Pruning**: depth limit, heuristic evaluation, and center-first move ordering.
2. **MCTS + UCT**: unbeatable algorithm and optimize parameters (`c` and `iterations`).
3. **Optimized Heuristic Rollout**: 5-level tactical priority + swap-remove frontier.
4. **UCT Ablation & Improvement**: UCT without the square-root and logarithm terms
5. **PUCB** (*Predictor-UCB*): evaluated across a 2x2 matrix of branching factor (`radius`) and simulation policy (`rollout_type`).

---

## Repository Structure

```text
Tic-tac-toe-AI/
├── src/
│   ├── game.py                      # Generalized Game(size, win_length), rules, actions, get winner
│   ├── minimax.py                   # Minimax_Agent (Standard Minimax & Alpha-Beta Pruning, node counter, evaluate)
│   ├── mcts.py                      # MCTS_Agent (random & heuristic rollout)
│   ├── heuristic_rollout.py         # 5-level tactical heuristic rollout with O(1) frontier & 1-direction threat scan
│   └── PUCB/
│       ├── pucb.py                  # Heuristic Predictor compute_prior (line_score + Softmax)
│       ├── theory.md                # PUCB theoretical notes
│       └── trace_pucb.md            # Step-by-step PUCB trace
├── test/                            # Quick visual match scripts (Random, Heuristic, PUCB tests)
│   ├── Heuristic_test/
│   │   ├── heuristic_no_ln_uct.py                  
│   │   ├── heuristic_no_sqrt_uct.py
│   │   └── heuristic_standard_uct.py
│   ├── Pucb_test/
│   │   ├── report.md
│   │   ├── pucb_vs_ucb_1.py                  
│   │   ├── pucb_vs_ucb_2.py
│   │   └── pucb_vs_ucb_3.py
│   └── Random_test/
│       ├── random_no_ln_uct.py                  
│       ├── random_no_sqrt_uct.py
│       └── random_standard_uct.py
├── experiment/
│   ├── runner.py                    # Shared play_game, play_match (role inversion), RandomAgent
│   ├── exp1_minimax_vs_ab.py        # EXP 1: Minimax vs. Alpha-Beta node count & speedup
│   ├── exp2_mcts_never_loses.py     # EXP 2: 3x3 MCTS zero-loss verification vs. Random/Minimax/Alpha-Beta
│   ├── exp3_c_iterations.py         # EXP 3: Exploration constant c x iterations grid search
│   ├── exp4_root_stats_n_vs_wn.py   # EXP 4: Root (W, N, W/N) tables & Robust Child (max N) vs. Max Child (max W/N)
│   ├── exp5_rollout_comparison.py   # EXP 5: MCTS Heuristic Rollout vs. Random Rollout (10x10)
│   ├── exp6_uct_variants.py         # EXP 6: UCT ablation (no_sqrt, no_ln) & PUCB vs. Standard UCT 2x2 matrix
│   └── experiment.md                # Experimental plan & hypotheses
├── results/
│   ├── *.csv                        # Raw experimental logs for EXP 1 - EXP 6
│   ├── *.png                        # High-resolution plots (300 DPI) for IEEE report
│   └── overall.md                   # Detailed analysis & reasoning for every experiment
├── requirements.txt                 # Python data libraries
└── README.md
```

---

## Algorithms & Key Design Choices

- **Game Engine (`game.py`):**
  - Immutable board state `(board_tuple, current_player)` with `X = +1`, `O = -1`, `empty = 0`.
  - Local win detection `wins_at(board, row, col)` checks only 4 directions around the last move instead of scanning the full board.
  - `candidate_actions(state, radius)` filters empty cells within Chebyshev distance `<= radius` of placed stones to control branching factor on 10x10.
- **Minimax + Alpha-Beta (`minimax.py`):**
  - Full search on 3x3; depth-limited search with sliding-window evaluation (`10^k` for unblocked windows) and center-first move ordering on 10x10.
- **MCTS Selection Policies (`mcts.py`, `PUCB/pucb.py`):**
  - `standard`: $\frac{W}{N} + c * \sqrt \frac{\ln(N_p)} {N}$
  - `no_sqrt`: $\frac{W}{N} + c * \frac{\ln(N_p)} {N}$
  - `no_ln`: $\frac{W}{N} + c * \sqrt \frac{N_p} {N}$
  - `pucb` (Prior-UCB): $x_i + \sqrt{1.5 * \frac{\ln(N_p)}{N_i}} - \frac{2.0}{P_i} * \sqrt{\frac{\ln(N_p)}{N_p}}$, with $P_i$ computed via Softmax over heuristic line-length scores.
- **Optimized Heuristic Rollout (`heuristic_rollout_OPTIMAL.py`):**
  - Priority: (1) Win now -> (2) Block opponent win -> (3) Create open-4 threat -> (4) Block opponent open-3/open-4 threat -> (5) Random move in `frontier`.
  - Uses `O(1)` swap-remove on `frontier` and incremental 1-direction threat updates (~2.2x slower than random rollout while winning 90% of games).

---

## Installation & Usage

### 1. Install Dependencies
Python 3.10+ is recommended.

```bash
pip install -r requirements.txt
```

### 2. Run Quick Match Tests
Always run from the **repository root** using `-m`:

```bash
python -m test.Random_test.random_standard_uct
python -m test.Heuristic_test.heuristic_standard_uct
python -m test.PUCB_test.pucb_vs_ucb_1
```

### 3. Reproduce All Experiments (EXP 1 – EXP 6)
All experiment scripts save CSV logs and 300-DPI PNG figures into `results/`, using fixed per-game seeds and 50-game role inversion (25 games as X, 25 games as O).

```bash
# Run a single experiment (EXP1 .. EXP6)
python -m run_exp EXP1

# Run multiple experiments sequentially
python -m run_exp EXP1 EXP2 EXP3

# Run all experiments that do not have results yet
python -m .run_exp ALL

# Force re-run and overwrite existing CSV/PNG results
python -m run_exp EXP1 --force

```

---

## Summary of Key Experimental Results

Full numerical tables and detailed reasoning are documented in [results/overall.md](results/overall.md).

| Experiment | Main Finding | Output Files |
|---|---|---|
| **EXP 1** (Minimax vs. Alpha-Beta) | Alpha-Beta prunes **97.86%** of nodes on 3x3 (`549,945 -> 11,757`, **40.9x faster**) and **80.37%** at `depth=3` on 10x10 (**4.9x faster**) while returning identical optimal moves. | `exp1_minimax_vs_ab.csv` |
| **EXP 2** (MCTS 3x3 Zero-Loss) | On 3x3 (50 games, role inversion), MCTS converges to **0 losses (100% not-lose)** against `Random`, `Minimax`, and `Alpha-Beta` from `iterations >= 1000`. | `exp2_mcts_never_loses.csv`, `exp2_not_lose_rate.png` |
| **EXP 3** (`c` x `iterations`) | On 10x10 vs. 500-iter baseline, `c = 0.5` leads at lower budgets (`94%` at 2000 iters), while theoretical **`c = 1.4` (~ `sqrt(2)`) reaches `100.0%` (50/50)** at 5000 iters; `c = 2.0` over-explores. | `exp3_c_iterations.csv`, `exp3_c_vs_iterations.png` |
| **EXP 4** (`W, N, W/N` & `max N`) | On 3x3 after corner `(0,0)`, MCTS allocates `358/1000` visits to optimal center `(1,1)` (~3x second best). `max N` (Robust Child) avoids high-variance low-visit outliers. | `exp4_root_stats_*.csv`, `exp4_max_n_vs_max_wn.csv` |
| **EXP 5** (Heuristic vs. Random Rollout) | On 10x10 (`radius=1`, 50 games), `heuristic_rollout_OPTIMAL` beats `random` rollout **88.0% vs. 10.0%** (500 iters) and **90.0% vs. 10.0%** (1000 iters) at only **2.18x** time cost. | `exp5_rollout_comparison.csv`, `exp5_rollout_comparison.png` |
| **EXP 6A** (UCT Ablation) | Removing `ln()` (`no_ln`) degrades performance to **42.0% vs. 58.0%** due to excessive exploration (`sqrt(N_p)`). Removing `sqrt()` (`no_sqrt`) scores **54.0% vs. 46.0%** at 1000 iters (early exploitation effect). | `exp6a_uct_ablation.csv`, `exp6a_uct_ablation.png` |
| **EXP 6B** (PUCB 2x2 Matrix) | PUCB expands only **1.76–2.11** root children (**2.8x–4.1x faster**) and dominates when branching is large: **98% (`r=None, random`)**, **94% (`r=None, heuristic`)**, **86% (`r=1, random`)**; however, at **`r=1, heuristic`**, Standard UCT wins **66% vs. 34%** due to PUCB's strict penalty (`c_p=2.0`) and heuristic prior bias. | `exp6b_pucb_2x2.csv`, `exp6b_pucb_2x2.png` |

---

## References

- _Standard UCB1_
1. P. Auer, N. Cesa-Bianchi, and P. Fischer, *"Finite-time Analysis of the Multiarmed Bandit Problem,"* Machine Learning, vol. 47, pp. 235–256, 2002.      

- _UCB1 Applied to Tree_                   
2. L. Kocsis and C. Szepesvári, *"Bandit Based Monte-Carlo Planning,"* ECML, pp. 282–293, 2006. 

- _Predictor-UCB_ 
3. C. D. Rosin, *"Multi-armed Bandits with Episode Context,"* ISAIM 2010 / Annals of Mathematics and Artificial Intelligence, vol. 61, pp. 203–230, 2011.

- _About MCTS: 4Processes; W; W/N ; Heuristic Rollout_
4. C. B. Browne et al., *"A Survey of Monte Carlo Tree Search Methods,"* IEEE Transactions on Computational Intelligence and AI in Games, vol. 4, no. 1, pp. 1–43, 2012.
