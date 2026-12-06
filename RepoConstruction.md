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
├── RepoConstruction.md
└── README.md
```