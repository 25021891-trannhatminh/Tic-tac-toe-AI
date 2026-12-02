# experiments/exp6_uct_variants.py
import csv
import os
import random
import matplotlib.pyplot as plt
from src.game import Game
from src.mcts import MCTS_Agent
from experiment.runner import play_game

NUMBER_OF_GAMES = 50
ITERATIONS_PER_MOVE = 1000


def run_head_to_head(game, challenger_agent, standard_agent, number_of_games, base_seed, label):
    """Đấu number_of_games ván đổi lượt đi trước giữa challenger_agent và standard_agent."""
    challenger_wins = 0
    draws = 0
    standard_wins = 0
    challenger_times = []
    standard_times = []
    challenger_expanded_list = []
    standard_expanded_list = []
    game_lengths = []

    print(f"\n--- Running: {label} ({number_of_games} games) ---", flush=True)
    for game_index in range(number_of_games):
        random.seed(base_seed + game_index)
        challenger_plays_first = (game_index < number_of_games // 2)

        if challenger_plays_first:
            winner, total_moves, x_time, o_time, x_exp, o_exp = play_game(
                game, challenger_agent, standard_agent
            )
            challenger_symbol = 1
            challenger_times.append(x_time)
            standard_times.append(o_time)
            challenger_expanded_list.append(x_exp)
            standard_expanded_list.append(o_exp)
        else:
            winner, total_moves, x_time, o_time, x_exp, o_exp = play_game(
                game, standard_agent, challenger_agent
            )
            challenger_symbol = -1
            challenger_times.append(o_time)
            standard_times.append(x_time)
            challenger_expanded_list.append(o_exp)
            standard_expanded_list.append(x_exp)

        game_lengths.append(total_moves)
        if winner is None:
            draws += 1
        elif winner == challenger_symbol:
            challenger_wins += 1
        else:
            standard_wins += 1

        if (game_index + 1) % 5 == 0 or (game_index + 1) == number_of_games:
            print(
                f"  Progress {game_index + 1:2d}/{number_of_games} | "
                f"Challenger W={challenger_wins:2d} D={draws:2d} L={standard_wins:2d}",
                flush=True,
            )

    return {
        "experiment": label,
        "n_games": number_of_games,
        "challenger_wins": challenger_wins,
        "draws": draws,
        "standard_wins": standard_wins,
        "challenger_win_rate": round(challenger_wins / number_of_games, 4),
        "standard_win_rate": round(standard_wins / number_of_games, 4),
        "average_moves": round(sum(game_lengths) / number_of_games, 2),
        "challenger_avg_expanded": round(sum(challenger_expanded_list) / number_of_games, 2),
        "standard_avg_expanded": round(sum(standard_expanded_list) / number_of_games, 2),
        "challenger_avg_time_seconds": round(sum(challenger_times) / number_of_games, 4),
        "standard_avg_time_seconds": round(sum(standard_times) / number_of_games, 4),
    }


def save_csv(file_path, rows):
    with open(file_path, "w", newline="") as csv_file:
        csv_writer = csv.DictWriter(csv_file, fieldnames=rows[0].keys())
        csv_writer.writeheader()
        csv_writer.writerows(rows)
    print(f"Saved -> {file_path}", flush=True)


def plot_ablation(ablation_rows):
    labels = [row["variant"] for row in ablation_rows]
    variant_rates = [row["challenger_win_rate"] * 100.0 for row in ablation_rows]
    standard_rates = [row["standard_win_rate"] * 100.0 for row in ablation_rows]

    x_positions = list(range(len(labels)))
    bar_width = 0.35

    plt.figure(figsize=(6.5, 4.2))
    bars_variant = plt.bar(
        [x - bar_width / 2 for x in x_positions], variant_rates, width=bar_width, label="UCT Variant"
    )
    bars_standard = plt.bar(
        [x + bar_width / 2 for x in x_positions], standard_rates, width=bar_width, label="Standard UCT"
    )
    for bar in list(bars_variant) + list(bars_standard):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2.0, height + 1.5, f"{height:.1f}%", ha="center", fontsize=10)

    plt.xticks(x_positions, labels)
    plt.ylim(0, 110)
    plt.ylabel("Win Rate (%)", fontsize=11)
    plt.title("UCT Ablation Study: no_sqrt & no_ln vs Standard UCT (10x10)", fontsize=11)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("results/exp6a_uct_ablation.png", dpi=300)
    plt.close()
    print("Saved plot -> results/exp6a_uct_ablation.png")


def plot_pucb_matrix(pucb_rows):
    labels = [f"radius={row['radius']}\n{row['rollout_type']}" for row in pucb_rows]
    pucb_rates = [row["challenger_win_rate"] * 100.0 for row in pucb_rows]
    standard_rates = [row["standard_win_rate"] * 100.0 for row in pucb_rows]

    x_positions = list(range(len(labels)))
    bar_width = 0.35

    plt.figure(figsize=(8.0, 4.5))
    bars_pucb = plt.bar(
        [x - bar_width / 2 for x in x_positions], pucb_rates, width=bar_width, label="PUCB"
    )
    bars_standard = plt.bar(
        [x + bar_width / 2 for x in x_positions], standard_rates, width=bar_width, label="Standard UCT"
    )
    for bar in list(bars_pucb) + list(bars_standard):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2.0, height + 1.5, f"{height:.1f}%", ha="center", fontsize=9.5)

    plt.xticks(x_positions, labels)
    plt.ylim(0, 110)
    plt.ylabel("Win Rate (%)", fontsize=11)
    plt.title("PUCB vs Standard UCT across Radius & Rollout Settings (10x10, 1000 iters)", fontsize=11)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("results/exp6b_pucb_2x2.png", dpi=300)
    plt.close()
    print("Saved plot -> results/exp6b_pucb_2x2.png")


def run_exp6():
    os.makedirs("results", exist_ok=True)
    game_10x10 = Game(size=10, win_length=5)
    #6A: Ablation UCT (no_sqrt vs standard, no_ln vs standard)
    print("=== EXP 6A: UCT Ablation (no_sqrt, no_ln vs standard) ===")
    ablation_rows = []
    for variant_name in ("no_sqrt", "no_ln"):
        challenger_agent = MCTS_Agent(
            game_10x10,
            iterations=ITERATIONS_PER_MOVE,
            radius=1,
            rollout_type="random",
            uct_variant=variant_name,
        )
        standard_agent = MCTS_Agent(
            game_10x10,
            iterations=ITERATIONS_PER_MOVE,
            radius=1,
            rollout_type="random",
            uct_variant="standard",
        )
        summary = run_head_to_head(
            game_10x10,
            challenger_agent,
            standard_agent,
            NUMBER_OF_GAMES,
            base_seed=600,
            label=f"{variant_name}_vs_standard",
        )
        summary["variant"] = variant_name
        ablation_rows.append(summary)
        save_csv("results/exp6a_uct_ablation.csv", ablation_rows)

    plot_ablation(ablation_rows)

    #B: 2x2 Matrix : PUCB vs Standard UCT
    print("\n=== EXP 6B: PUCB vs Standard UCT (2x2 Matrix: radius x rollout_type) ===")
    pucb_configs = [
        (None, "random",    "PUCB_vs_Std_r:None_random"),
        (1,    "random",    "PUCB_vs_Std_r:1_random"),
        (1,    "heuristic", "PUCB_vs_Std_r:1_heuristic"),
        (None, "heuristic", "PUCB_vs_Std_r:None_heuristic"),
    ]

    pucb_rows = []
    for config_index, (radius_value, rollout_type, label) in enumerate(pucb_configs):
        pucb_agent = MCTS_Agent(
            game_10x10,
            iterations=ITERATIONS_PER_MOVE,
            radius=radius_value,
            rollout_type=rollout_type,
            uct_variant="pucb",
        )
        standard_agent = MCTS_Agent(
            game_10x10,
            iterations=ITERATIONS_PER_MOVE,
            radius=radius_value,
            rollout_type=rollout_type,
            uct_variant="standard",
        )
        summary = run_head_to_head(
            game_10x10,
            pucb_agent,
            standard_agent,
            NUMBER_OF_GAMES,
            base_seed=700 + config_index * 100,
            label=label,
        )
        summary["radius"] = "None" if radius_value is None else str(radius_value)
        summary["rollout_type"] = rollout_type
        pucb_rows.append(summary)
        save_csv("results/exp6b_pucb_2x2.csv", pucb_rows)

    plot_pucb_matrix(pucb_rows)


if __name__ == "__main__":
    run_exp6()