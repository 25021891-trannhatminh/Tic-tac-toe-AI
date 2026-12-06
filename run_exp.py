import os
import sys
from experiment.exp1_minimax_vs_ab import run_exp1
from experiment.exp2_mcts_never_loses import run_exp2
from experiment.exp3_c_iterations import run_exp3
from experiment.exp4_root_stats_n_vs_wn import run_exp4
from experiment.exp5_rollout_comparison import run_exp5
from experiment.exp6_uct_variants import run_exp6
EXPERIMENTS = {
    "EXP1": (run_exp1, ["results/exp1_minimax_vs_ab.csv"]),
    "EXP2": (run_exp2, ["results/exp2_mcts_never_loses.csv"]),
    "EXP3": (run_exp3, ["results/exp3_c_iterations.csv"]),
    "EXP4": (
        run_exp4,
        [
            "results/exp4_root_stats_3x3.csv",
            "results/exp4_root_stats_10x10.csv",
            "results/exp4_max_n_vs_max_wn.csv",
        ],
    ),
    "EXP5": (run_exp5, ["results/exp5_rollout_comparison.csv"]),
    "EXP6": (
        run_exp6,
        ["results/exp6a_uct_ablation.csv", "results/exp6b_pucb_2x2.csv"],
    ),
}

def run_single_experiment(experiment_key, force_overwrite=False):
    experiment_function, output_files = EXPERIMENTS[experiment_key]
    existing_files = [path for path in output_files if os.path.exists(path)]
    if existing_files and not force_overwrite:
        print(f"[{experiment_key}] Result already exists: {existing_files}")
        print(f"[{experiment_key}] Skipped to avoid overwriting. Use '--force' to re-run.")
        return
    print(f"\n>>> Starting {experiment_key} ...")
    experiment_function()

def main():
    arguments = sys.argv[1:]
    force_overwrite = "--force" in arguments
    selected_keys = [arg.upper() for arg in arguments if arg != "--force"]
    if not selected_keys:
        print("Available experiments: EXP1, EXP2, EXP3, EXP4, EXP5, EXP6, ALL")
        user_input = input("Enter experiment name (e.g. EXP1): ").strip().upper()
        if not user_input:
            return
        selected_keys = user_input.split()
    if "ALL" in selected_keys:
        selected_keys = list(EXPERIMENTS.keys())
    for experiment_key in selected_keys:
        if experiment_key not in EXPERIMENTS:
            print(f"Unknown experiment: '{experiment_key}'. Choose from {list(EXPERIMENTS.keys())} or ALL.")
            continue
        run_single_experiment(experiment_key, force_overwrite=force_overwrite)
if __name__ == "__main__":
    main()