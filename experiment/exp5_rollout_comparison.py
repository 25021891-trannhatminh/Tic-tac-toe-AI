# experiments/exp5_rollout_comparison.py
import csv
import os
import random
import matplotlib.pyplot as plt
from src.game import Game
from src.mcts import MCTS_Agent
from experiment.runner import play_game

NUMBER_OF_GAMES = 50
ITERATION_LEVELS = [500, 1000]


def run_match_with_progress(game, heuristic_agent, random_agent, number_of_games, base_seed):
    """Đấu number_of_games ván đổi lượt đi trước, in tiến độ từng ván."""
    heuristic_wins = 0
    draws = 0
    random_wins = 0
    heuristic_times = []
    random_times = []
    game_lengths = []

    for game_index in range(number_of_games):
        random.seed(base_seed + game_index)
        #Role Inversion
        heuristic_plays_first = (game_index < number_of_games // 2)

        if heuristic_plays_first:
            winner, total_moves, x_time, o_time, _, _ = play_game(game, heuristic_agent, random_agent)
            heuristic_symbol = 1
            heuristic_times.append(x_time)
            random_times.append(o_time)
        else:
            winner, total_moves, x_time, o_time, _, _ = play_game(game, random_agent, heuristic_agent)
            heuristic_symbol = -1
            heuristic_times.append(o_time)
            random_times.append(x_time)

        game_lengths.append(total_moves)
        if winner is None:
            draws += 1
        elif winner == heuristic_symbol:
            heuristic_wins += 1
        else:
            random_wins += 1

        if (game_index + 1) % 5 == 0 or (game_index + 1) == number_of_games:
            print(
                f"  Progress {game_index + 1:2d}/{number_of_games} | "
                f"Heuristic W={heuristic_wins:2d} D={draws:2d} L={random_wins:2d}",
                flush=True,
            )

    return {
        "n_games": number_of_games,
        "heuristic_wins": heuristic_wins,
        "draws": draws,
        "random_wins": random_wins,
        "heuristic_win_rate": round(heuristic_wins / number_of_games, 4),
        "random_win_rate": round(random_wins / number_of_games, 4),
        "average_moves": round(sum(game_lengths) / number_of_games, 2),
        "heuristic_avg_time_seconds": round(sum(heuristic_times) / number_of_games, 4),
        "random_avg_time_seconds": round(sum(random_times) / number_of_games, 4),
    }


def plot_exp5(result_rows):
    labels = [f"{row['iterations']} iters" for row in result_rows]
    heuristic_rates = [row["heuristic_win_rate"] * 100.0 for row in result_rows]
    random_rates = [row["random_win_rate"] * 100.0 for row in result_rows]

    x_positions = list(range(len(labels)))
    bar_width = 0.35

    plt.figure(figsize=(6.5, 4.2))
    bars_heuristic = plt.bar(
        [x - bar_width / 2 for x in x_positions],
        heuristic_rates,
        width=bar_width,
        label="Heuristic Rollout (v2)",
    )
    bars_random = plt.bar(
        [x + bar_width / 2 for x in x_positions],
        random_rates,
        width=bar_width,
        label="Random Rollout",
    )

    for bar in list(bars_heuristic) + list(bars_random):
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2.0,
            height + 1.5,
            f"{height:.1f}%",
            ha="center",
            va="bottom",
            fontsize=10,
        )

    plt.xticks(x_positions, labels)
    plt.ylim(0, 110)
    plt.ylabel("Win Rate (%)", fontsize=11)
    plt.title("MCTS Heuristic Rollout vs Random Rollout (10x10, radius=1)", fontsize=11)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()

    plot_path = "results/exp5_rollout_comparison.png"
    plt.savefig(plot_path, dpi=300)
    plt.close()
    print(f"Saved plot -> {plot_path}")


def run_exp5():
    os.makedirs("results", exist_ok=True)
    game_10x10 = Game(size=10, win_length=5)
    result_rows = []

    print(f"=== EXP 5: MCTS Heuristic Rollout vs Random Rollout (10x10, {NUMBER_OF_GAMES} games) ===")
    for num_iterations in ITERATION_LEVELS:
        print(f"\n--- Running iterations = {num_iterations} ---")
        heuristic_agent = MCTS_Agent(
            game_10x10, iterations=num_iterations, radius=1, rollout_type="heuristic"
        )
        random_agent = MCTS_Agent(
            game_10x10, iterations=num_iterations, radius=1, rollout_type="random"
        )

        match_summary = run_match_with_progress(
            game_10x10, heuristic_agent, random_agent, NUMBER_OF_GAMES, base_seed=500
        )
        match_summary["iterations"] = num_iterations
        result_rows.append(match_summary)

        print(
            f"Summary (iter={num_iterations}): "
            f"Heuristic={match_summary['heuristic_win_rate']:.1%} "
            f"({match_summary['heuristic_avg_time_seconds']:.3f}s/move) vs "
            f"Random={match_summary['random_win_rate']:.1%} "
            f"({match_summary['random_avg_time_seconds']:.3f}s/move)"
        )

    csv_path = "results/exp5_rollout_comparison.csv"
    field_names = [
        "iterations", "n_games", "heuristic_wins", "draws", "random_wins",
        "heuristic_win_rate", "random_win_rate", "average_moves",
        "heuristic_avg_time_seconds", "random_avg_time_seconds",
    ]
    with open(csv_path, "w", newline="") as csv_file:
        csv_writer = csv.DictWriter(csv_file, fieldnames=field_names)
        csv_writer.writeheader()
        csv_writer.writerows(result_rows)
    print(f"\nSaved -> {csv_path}")

    plot_exp5(result_rows)


if __name__ == "__main__":
    run_exp5()