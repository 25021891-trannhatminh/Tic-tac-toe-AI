import random
import time


class RandomAgent:
    """Đối thủ đánh ngẫu nhiên (dùng cho Exp 2 & baseline)."""
    def __init__(self, game):
        self.game = game

    def best_move(self, state):
        return random.choice(self.game.legal_actions(state))


def play_game(game, x_agent, o_agent):
    """Chạy 1 ván: x_agent cầm X (1), o_agent cầm O (-1).
    Trả về (winner, moves, x_time, o_time, x_exp, o_exp).
    """
    state = game.initial_state()
    last = None
    moves = 0
    times = {1: 0.0, -1: 0.0}
    turns = {1: 0, -1: 0}
    expanded = {1: 0, -1: 0}

    while not game.is_terminal(state, last):
        p = state[1]
        agent = x_agent if p == 1 else o_agent
        t0 = time.perf_counter()
        last = agent.best_move(state)
        times[p] += time.perf_counter() - t0
        turns[p] += 1
        if hasattr(agent, "root") and agent.root is not None:
            expanded[p] += len(agent.root.childrens)
        state = game.next_state(state, last)
        moves += 1

    winner = game.get_winner(state, last)
    return (
        winner,
        moves,
        times[1] / max(1, turns[1]),
        times[-1] / max(1, turns[-1]),
        expanded[1] / max(1, turns[1]),
        expanded[-1] / max(1, turns[-1]),
    )


def play_match(game, agent_a, agent_b, n_games=50, base_seed=0):
    """Đấu n_games ván, ĐỔI LƯỢT ĐI TRƯỚC (nửa đầu A đi X, nửa sau B đi X).
    Trả về dict kết quả theo góc nhìn của agent_a.
    """
    wins = draws = losses = 0
    a_times, b_times, a_exps, b_exps, lengths = [], [], [], [], []

    for i in range(n_games):
        random.seed(base_seed + i)
        a_is_x = (i < n_games // 2) # Xác định Agent A or B đi X

        if a_is_x:
            winner, move_counter, time_x, time_o, expand_x, expand_o = play_game(game, agent_a, agent_b)
            a_win_val = 1   # a = X player + a win -> win_value = 1
            a_times.append(time_x); b_times.append(time_o)
            a_exps.append(expand_x);  b_exps.append(expand_o)
        else:
            winner, move_counter, time_x, time_o, expand_x, expand_o = play_game(game, agent_b, agent_a)
            a_win_val = -1  # a = O player + a win -> win_value = -1
            a_times.append(time_o); b_times.append(time_x)
            a_exps.append(expand_o);  b_exps.append(expand_x)

        lengths.append(move_counter)
        if winner is None:
            draws += 1
        elif winner == a_win_val:
            wins += 1
        else:
            losses += 1

    return {
        "n_games": n_games,
        "A_wins": wins,
        "draws": draws,
        "A_losses": losses,
        "A_win_rate": wins / n_games,
        "A_score_rate": (wins + 0.5 * draws) / n_games,
        "avg_moves": sum(lengths) / n_games,
        "A_avg_time": sum(a_times) / n_games,
        "B_avg_time": sum(b_times) / n_games,
        "A_avg_expanded": sum(a_exps) / n_games,
        "B_avg_expanded": sum(b_exps) / n_games,
    }