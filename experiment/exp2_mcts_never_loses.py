# experiments/exp2_mcts_never_loses.py
"""
EXP_2 : Proving MCTS --> never loses (comparing to Standard/Optimized Minimax)

-----------------------

1. Tree 3x3 rất nhỏ (tối đa 9! = 362,880 đường đi, ~5,478 thế cờ hợp lệ).
   Với vài nghìn iteration, UCT phủ gần hết các nhánh quan trọng.
2. UCT hội tụ về giá trị Minimax khi iteration -> vô hạn
    xác suất chọn nước tối ưu -> 1

Cấu trúc thí nghiệm:
  Phần A: MCTS (Random rollout) vs (Random, Minimax chuẩn, Minimax + Alpha-Beta), đổi lượt đi trước, quét iteration 
            -> bảng thắng/hòa/thua + đồ thị tỷ lệ không thua.
  Phần B: 
"""
import csv
import os
import math
import random
import matplotlib.pyplot as plt
from src.game import Game
from src.mcts import MCTS_Agent
from src.minimax import Minimax_Agent
from experiment.runner import play_match, RandomAgent

ITERATIONS = [100, 500, 1000, 2000, 5000]
N_GAMES = 50
N_GAMES_STANDARD_MINIMAX = 10     # Minimax chuẩn (không cắt tỉa) chậm ~550k nút/nước đầu
C = math.sqrt(2)             
EXHAUSTIVE_ITERATIONS = 2000
BOARD_SIZE = 3
WIN_LENGTH = 3

def make_opponents(game):
    """("Type", "Agent", "Số game") - các đối thủ cho Phần A."""
    return [
        ("Random", RandomAgent(game), N_GAMES),
        ("Minimax", Minimax_Agent(game, use_alpha_beta=False), N_GAMES_STANDARD_MINIMAX),
        ("Alpha-Beta", Minimax_Agent(game, use_alpha_beta=True), N_GAMES),
    ]


def run_exp2():
    os.makedirs("results", exist_ok=True)


    game = Game(BOARD_SIZE, WIN_LENGTH)
    opponents = make_opponents(game)

    # Phần A: 
    rows = []
    for opponent_name, opponent, n_games in opponents:
        for iters in ITERATIONS:
            agent = MCTS_Agent(game, iterations=iters, c=C, radius=None, rollout_type="random") # MCTS Agent test
            res = play_match(game, agent, opponent, n_games=n_games, base_seed=200)
            row = {
                "opponent": opponent_name,
                "iterations": iters,
                "n_games": n_games,
                "wins": res["A_wins"],
                "draws": res["draws"],
                "losses": res["A_losses"],
                "loss_rate": round(res["A_losses"] / n_games, 4),
                "not_lose_rate": round((res["A_wins"] + res["draws"]) / n_games, 4),
                "score_rate": round(res["A_score_rate"], 4),
                "avg_time_s": round(res["A_avg_time"], 4),
            }
            rows.append(row)
            print(f"vs {opponent_name:10s} | iter={iters:<4} -> W={row['wins']:2d} D={row['draws']:2d} "
                  f"L={row['losses']:2d} | not_lose={row['not_lose_rate']:.2%} | {row['avg_time_s']:.3f}s/move")

    csv_path = "results/exp2_mcts_never_loses.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"Saved -> {csv_path}")
    plot_exp2(rows)


def plot_exp2(rows):
    plt.figure(figsize=(7, 4.5))
    markers = ["o", "s", "^"]
    opponent_names = []
    for r in rows:
        if r["opponent"] not in opponent_names:
            opponent_names.append(r["opponent"])
    for name, mk in zip(opponent_names, markers):
        sub = [r for r in rows if r["opponent"] == name]
        xs = [r["iterations"] for r in sub]
        ys = [r["not_lose_rate"] * 100 for r in sub]
        plt.plot(xs, ys, marker=mk, linewidth=2, label=f"vs {name}")

    plt.xlabel("Iterations per Move", fontsize=11)
    plt.ylabel("Not-Lose Rate (Win + Draw) (%)", fontsize=11)
    plt.title("MCTS Never Loses? Tic-Tac-Toe 3x3", fontsize=12)
    plt.xticks(ITERATIONS)
    plt.ylim(0, 105)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()

    png_path = "results/exp2_not_lose_rate.png"
    plt.savefig(png_path, dpi=300)
    plt.close()
    print(f"Saved plot -> {png_path}")


if __name__ == "__main__":
    run_exp2()
