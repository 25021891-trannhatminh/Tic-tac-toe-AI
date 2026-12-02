# experiments/exp2_mcts_3x3.py
import csv
import os
from src.game import Game
from src.minimax import Minimax_Agent
from src.mcts import MCTS_Agent
from experiment.runner import RandomAgent, play_match

NUMBER_OF_GAMES = 50


def run_exp2():
    os.makedirs("results", exist_ok=True)
    print(f"=== EXP 2: Verify MCTS 3x3 never loses ({NUMBER_OF_GAMES} games/pair, swap first player) ===")

    game_3x3 = Game(size=3, win_length=3)
    random_opponent = RandomAgent(game_3x3)
    minimax_opponent = Minimax_Agent(game_3x3, use_alpha_beta=True)

    opponents = [
        ("Random", random_opponent),
        ("Minimax_AlphaBeta", minimax_opponent),
    ]

    result_rows = []
    for num_iterations in (100, 500, 1000, 2000):
        mcts_agent = MCTS_Agent(
            game_3x3,
            iterations=num_iterations,
            rollout_type="heuristic",
        )
        for opponent_name, opponent_agent in opponents:
            match_result = play_match(
                game_3x3,
                mcts_agent,
                opponent_agent,
                n_games=NUMBER_OF_GAMES,
                base_seed=100,
            )
            non_loss_rate = (match_result["A_wins"] + match_result["draws"]) / NUMBER_OF_GAMES

            row = {
                "iterations": num_iterations,
                "opponent": opponent_name,
                "wins": match_result["A_wins"],
                "draws": match_result["draws"],
                "losses": match_result["A_losses"],
                "win_rate": round(match_result["A_win_rate"], 4),
                "non_loss_rate": round(non_loss_rate, 4),
                "average_time_seconds": round(match_result["A_avg_time"], 4),
            }
            result_rows.append(row)
            print(
                f"MCTS({num_iterations:4d}) vs {opponent_name:17s} | "
                f"W={row['wins']:2d} D={row['draws']:2d} L={row['losses']:2d} | "
                f"non_loss={row['non_loss_rate']:.1%} | {row['average_time_seconds']:.3f}s/move"
            )

    csv_path = "results/exp2_mcts_3x3.csv"
    with open(csv_path, "w", newline="") as csv_file:
        csv_writer = csv.DictWriter(csv_file, fieldnames=result_rows[0].keys())
        csv_writer.writeheader()
        csv_writer.writerows(result_rows)
    print(f"Saved -> {csv_path}")


if __name__ == "__main__":
    run_exp2()