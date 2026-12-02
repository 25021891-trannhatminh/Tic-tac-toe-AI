# experiments/exp4_root_stats_n_vs_wn.py
import csv
import os
from src.game import Game
from src.mcts import MCTS_Agent
from experiment.runner import play_match


def extract_root_statistics(mcts_agent):
    """Lấy bảng thống kê (action, visits N, wins W, win_rate W/N) tại nút gốc, sắp theo N giảm dần."""
    statistics_rows = []
    for child_node in mcts_agent.root.childrens:
        visits = child_node.N
        wins = child_node.W
        win_rate = wins / visits if visits > 0 else 0.0
        statistics_rows.append({
            "action": child_node.action,
            "wins_W": round(wins, 2),
            "visits_N": visits,
            "win_rate_W_over_N": round(win_rate, 4),
        })
    statistics_rows.sort(key=lambda row: row["visits_N"], reverse=True)
    return statistics_rows


def save_rows_to_csv(file_path, rows):
    with open(file_path, "w", newline="") as csv_file:
        csv_writer = csv.DictWriter(csv_file, fieldnames=rows[0].keys())
        csv_writer.writeheader()
        csv_writer.writerows(rows)
    print(f"Saved -> {file_path}")


class MaxWinRateMCTSAgent(MCTS_Agent):
    """Biến thể chỉ khác ở bước chốt nước cuối: chọn con có W/N lớn nhất thay vì N lớn nhất."""

    def best_move(self, state):
        super().best_move(state)  # chạy đủ iterations và xây xong self.root
        best_child_by_win_rate = max(
            self.root.childrens,
            key=lambda child_node: child_node.W / child_node.N if child_node.N > 0 else -1.0,
        )
        return best_child_by_win_rate.action


def run_exp4():
    os.makedirs("results", exist_ok=True)
    #A: Bảng W, N, W/N tại nút gốc (3x3 và 10x10)
    print("=== EXP 4A: Root Statistics (W, N, W/N) on 3x3 ===")
    game_3x3 = Game(size=3, win_length=3)
    # Thế cờ 3x3 điển hình (X đã đi góc (0,0), lượt O cần chọn (1,1) để không thua)
    state_3x3 = game_3x3.next_state(game_3x3.initial_state(), (0, 0))
    agent_3x3 = MCTS_Agent(game_3x3, iterations=1000, seed=42, rollout_type="random")
    chosen_move_3x3 = agent_3x3.best_move(state_3x3)

    rows_3x3 = extract_root_statistics(agent_3x3)
    print(f"Chosen by max N: {chosen_move_3x3}")
    for row in rows_3x3:
        print(f"  action={str(row['action']):8s} | W={row['wins_W']:6.1f} | "
              f"N={row['visits_N']:4d} | W/N={row['win_rate_W_over_N']:.4f}")
    save_rows_to_csv("results/exp4_root_stats_3x3.csv", rows_3x3)

    print("\n=== EXP 4A: Root Statistics (W, N, W/N) on 10x10 ===")
    game_10x10 = Game(size=10, win_length=5)
    state_10x10 = game_10x10.initial_state()
    for opening_move in [(5, 5), (5, 6), (4, 4), (6, 6), (4, 5)]:
        state_10x10 = game_10x10.next_state(state_10x10, opening_move)

    agent_10x10 = MCTS_Agent(
        game_10x10, iterations=1000, seed=42, radius=1, rollout_type="heuristic"
    )
    chosen_move_10x10 = agent_10x10.best_move(state_10x10)

    rows_10x10 = extract_root_statistics(agent_10x10)
    best_by_win_rate = max(rows_10x10, key=lambda row: row["win_rate_W_over_N"])
    print(f"Chosen by max N   : {chosen_move_10x10} (N={rows_10x10[0]['visits_N']}, W/N={rows_10x10[0]['win_rate_W_over_N']})")
    print(f"Chosen by max W/N : {best_by_win_rate['action']} (N={best_by_win_rate['visits_N']}, W/N={best_by_win_rate['win_rate_W_over_N']})")
    for row in rows_10x10[:10]:  # in top 10 con nhiều N nhất
        print(f"  action={str(row['action']):8s} | W={row['wins_W']:6.1f} | "
              f"N={row['visits_N']:4d} | W/N={row['win_rate_W_over_N']:.4f}")
    save_rows_to_csv("results/exp4_root_stats_10x10.csv", rows_10x10)

    # PHẦN B: Đấu trực tiếp Robust Child (max N) vs Max Child (max W/N)
    print("\n=== EXP 4B: Robust Child (max N) vs Max Child (max W/N) on 10x10 (50 games) ===")
    number_of_games = 50
    robust_agent = MCTS_Agent(
        game_10x10, iterations=500, radius=None, rollout_type="random"
    )
    max_win_rate_agent = MaxWinRateMCTSAgent(
        game_10x10, iterations=500, radius=None, rollout_type="random"
    )

    match_result = play_match(
        game_10x10,
        robust_agent,
        max_win_rate_agent,
        n_games=number_of_games,
        base_seed=400,
    )
    comparison_row = {
        "board": "10x10",
        "iterations": 500,
        "n_games": number_of_games,
        "max_N_wins": match_result["A_wins"],
        "draws": match_result["draws"],
        "max_WN_wins": match_result["A_losses"],
        "max_N_win_rate": round(match_result["A_win_rate"], 4),
    }
    print(
        f"max N vs max W/N | W={comparison_row['max_N_wins']} "
        f"D={comparison_row['draws']} L={comparison_row['max_WN_wins']} | "
        f"max N win_rate={comparison_row['max_N_win_rate']:.1%}"
    )
    save_rows_to_csv("results/exp4_max_n_vs_max_wn.csv", [comparison_row])


if __name__ == "__main__":
    run_exp4()