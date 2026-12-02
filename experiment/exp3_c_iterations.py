# experiments/exp3_c_iterations.py
import csv
import os
import matplotlib.pyplot as plt
from src.game import Game
from src.mcts import MCTS_Agent
from experiment.runner import play_match

C_VALUES = [0.5, 1.0, 1.4, 2.0]
ITERATIONS = [100, 500, 1000, 2000, 5000]
N_GAMES = 50
BOARD_SIZE = 10
WIN_LENGTH = 5


def run_exp3(): 
    os.makedirs("results", exist_ok=True)   # Tạo folder "results" lưu kết quả

    game = Game(BOARD_SIZE, WIN_LENGTH)
    baseline = MCTS_Agent(game, iterations=500, c=1.4, radius=1, rollout_type="random") # Agent cố định

    rows = []   # Lưu result thay đổi const, iterations
    for c in C_VALUES:
        for iters in ITERATIONS:
            agent = MCTS_Agent(game, iterations=iters, c=c, radius=1, rollout_type="random")    # Agent thí nghiệm
            res = play_match(game, agent, baseline, n_games=N_GAMES, base_seed=300)
            row = {
                "c": c,
                "iterations": iters,
                "wins": res["A_wins"],
                "draws": res["draws"],
                "losses": res["A_losses"],
                "win_rate": round(res["A_win_rate"], 4),
                "score_rate": round(res["A_score_rate"], 4),
                "avg_time_s": round(res["A_avg_time"], 4),
            }
            rows.append(row)
            print(f"c={c:<3} | iter={iters:<4} -> W={row['wins']:2d} D={row['draws']:2d} "
                  f"L={row['losses']:2d} | win_rate={row['win_rate']:.2%} | {row['avg_time_s']:.3f}s/move")

    # Lưu CSV
    csv_path = "results/exp3_c_iterations.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"Saved -> {csv_path}")


    plot_exp3(rows)


def plot_exp3(rows):
    plt.figure(figsize=(7, 4.5))
    markers = ["o", "s", "^", "D"]
    for c, mk in zip(C_VALUES, markers):
        sub = [r for r in rows if r["c"] == c]
        xs = [r["iterations"] for r in sub]
        ys = [r["win_rate"] * 100 for r in sub]
        plt.plot(xs, ys, marker=mk, linewidth=2, label=f"c = {c}")

    plt.xlabel("Iterations per Move", fontsize=11)
    plt.ylabel("Win Rate vs Baseline (%)", fontsize=11)
    plt.title("Effect of Exploration Constant c and Iterations (10x10 Gomoku)", fontsize=12)
    plt.xticks(ITERATIONS)
    plt.ylim(0, 100)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()

    png_path = "results/exp3_c_vs_iterations.png"
    plt.savefig(png_path, dpi=300)
    plt.close()
    print(f"Saved plot -> {png_path}")


if __name__ == "__main__":
    run_exp3()