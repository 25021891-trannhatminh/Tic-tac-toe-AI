from src.game import Game
from src.mcts import MCTS_Agent
import time 
game = Game(10, 5)
x_player = MCTS_Agent(game = game,radius=None,rollout_type="heuristic",uct_variant="pucb")
o_player = MCTS_Agent(game = game,radius=None,rollout_type="heuristic",uct_variant="standard")

interval = float(input("Interval Input: ").strip())
state = game.initial_state()
last = None
while not game.is_terminal(state, last):
    agent = x_player if state[1] ==1 else o_player
    t0 = time.perf_counter()
    last = agent.best_move(state) 
    dt = time.perf_counter() - t0
    state = game.next_state(state, last)
    print(f"[{agent.uct_variant}] move={last} | expanded={len(agent.root.childrens)} | time={dt:.2f}s")
    print(game.render(state), "\n")
    time.sleep(interval)

winner = game.get_winner(state, last)
print("Result :", {1: "PUCB wins", -1: "Standard UCB1 wins", None: "draw"}[winner])