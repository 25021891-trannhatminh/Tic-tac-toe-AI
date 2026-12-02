# experiments/exp1_minimax_vs_ab.py
import csv
import os
import time
from src.game import Game
from src.minimax import Minimax_Agent


def run_exp1():
    os.makedirs("results", exist_ok=True)
    print("=== EXP 1: Standard Minimax vs Alpha-Beta Pruning ===")
    result_rows = []

    # 1. Bàn 3x3: tìm kiếm đầy đủ từ trạng thái bàn trống
    game_3x3 = Game(size=3, win_length=3)
    state_3x3 = game_3x3.initial_state()
    baseline_minimax_nodes = None

    for use_alpha_beta in (False, True):
        agent = Minimax_Agent(game_3x3, use_alpha_beta=use_alpha_beta)
        start_time = time.perf_counter()
        chosen_move = agent.best_move(state_3x3)
        elapsed_seconds = time.perf_counter() - start_time

        if not use_alpha_beta:
            baseline_minimax_nodes = agent.nodes
            pruned_percent = 0.0
        else:
            pruned_percent = (1.0 - agent.nodes / baseline_minimax_nodes) * 100.0

        algorithm_name = "Alpha-Beta" if use_alpha_beta else "Minimax"
        row = {
            "board": "3x3",
            "depth": "full",
            "algorithm": algorithm_name,
            "move": chosen_move,
            "nodes": agent.nodes,
            "pruned_percent": round(pruned_percent, 2),
            "time_seconds": round(elapsed_seconds, 4),
        }
        result_rows.append(row)
        print(
            f"[3x3 full]  {algorithm_name:10s} | move={chosen_move} | "
            f"nodes={agent.nodes:7d} | pruned={row['pruned_percent']:6.2f}% | "
            f"{row['time_seconds']:.4f}s"
        )

    # 2. Bàn 10x10: giới hạn độ sâu depth = 1, 2, 3 (radius = 1, bàn có sẵn 4 quân)
    game_10x10 = Game(size=10, win_length=5)
    state_10x10 = game_10x10.initial_state()
    opening_moves = [(5, 5), (5, 6), (4, 4), (6, 6)]
    for move in opening_moves:
        state_10x10 = game_10x10.next_state(state_10x10, move)

    for search_depth in (1, 2, 3):
        baseline_minimax_nodes = None
        for use_alpha_beta in (False, True):
            agent = Minimax_Agent(
                game_10x10,
                use_alpha_beta=use_alpha_beta,
                max_depth=search_depth,
                radius=1,
            )
            start_time = time.perf_counter()
            chosen_move = agent.best_move(state_10x10)
            elapsed_seconds = time.perf_counter() - start_time

            if not use_alpha_beta:
                baseline_minimax_nodes = agent.nodes
                pruned_percent = 0.0
            else:
                pruned_percent = (1.0 - agent.nodes / baseline_minimax_nodes) * 100.0

            algorithm_name = "Alpha-Beta" if use_alpha_beta else "Minimax"
            row = {
                "board": "10x10",
                "depth": search_depth,
                "algorithm": algorithm_name,
                "move": chosen_move,
                "nodes": agent.nodes,
                "pruned_percent": round(pruned_percent, 2),
                "time_seconds": round(elapsed_seconds, 4),
            }
            result_rows.append(row)
            print(
                f"[10x10 d={search_depth}] {algorithm_name:10s} | move={chosen_move} | "
                f"nodes={agent.nodes:7d} | pruned={row['pruned_percent']:6.2f}% | "
                f"{row['time_seconds']:.4f}s"
            )

    csv_path = "results/exp1_minimax_vs_ab.csv"
    with open(csv_path, "w", newline="") as csv_file:
        csv_writer = csv.DictWriter(csv_file, fieldnames=result_rows[0].keys())
        csv_writer.writeheader()
        csv_writer.writerows(result_rows)
    print(f"Saved -> {csv_path}")


if __name__ == "__main__":
    run_exp1()