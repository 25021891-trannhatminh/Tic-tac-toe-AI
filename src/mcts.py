import math
import random
from .heuristic_rollout_OPTIMAL import heuristic_rollout
from src.PUCB.pucb import compute_prior

class Node:
    def __init__(self, state, parent=None, action=None, game=None, radius=None,prior = 1,use_pucb =False):
        self.state = state                   # current state = (board,player)
        self.parent = parent
        self.action = action                 # last action của Parent Node
        self.childrens = []                  # list Child Node
        self.N = 0                           # số lần thăm Node
        self.W = 0.0                         # số lần win Node khi simulate
        self.parent_player = - state[1]      # Player từ Parent (NOTE: Do W = số lần win nếu parent_player chọn Node này -> winner_simulate = parent_player)

        #BONUS 
        self.prior = prior                   # Prior cua node hien tai (POV: Parent)    
        self.priors = {}                     # dict {action:P_i} : Độ ưu tiên của các nước đi (tính từ node này)

        # Check game done ?
        if action is not None:
            self.winner = game.get_winner(state, action)
        else:
            self.winner = game.get_winner(state)
        self.is_terminal = (self.winner is not None) or game.is_full(state)

        # Create new actions []
        if self.is_terminal:
            self.untried_actions = []
        else:
            actions = game.candidate_actions(state,radius)
            """
            If there is a win-now move in actions , prioring it first
            """
            win_move = None
            board,player = state 
            board_copy = [list(r) for r in board]
            for row, col in actions:
                board_copy[row][col] = player
                if game.wins_at(board_copy,row,col):
                    win_move = (row,col)
                    break 
                board_copy[row][col] = 0
            chosen_actions =[win_move] if win_move else actions

            if use_pucb:
                self.priors = compute_prior(game,state,chosen_actions)
                self.untried_actions = sorted(chosen_actions,key= lambda arg : self.priors[arg])
            else:
                self.untried_actions = chosen_actions
                random.shuffle(self.untried_actions)

    def is_fully_expanded(self):
        return len(self.untried_actions) == 0

    def uct_value(self, const,variant= "standard"):
        if self.N == 0:
            return float("inf")
        exploit = self.W / self.N

        if variant == "standard":       # UCT standard: W/N + c * sqrt(ln(N_p) / N)
            explore = const * math.sqrt(math.log(self.parent.N) / self.N)
        elif variant == "no_sqrt":      # No_SQRT:    W/N + c * (ln(N_p) / N)
            explore = const * (math.log(self.parent.N) / self.N)
        elif variant == "no_ln":        # No_Ln:     W/N + c * sqrt(N_p / N)
            explore = const * math.sqrt(self.parent.N / self.N)
        else:
            raise ValueError(f"Unknown uct_variant: {variant}")
        return exploit + explore

    #Bonus 
    def pucb_value(self,n_parent,c_p=2):
        log_nparent = math.log(n_parent)
        m = (c_p/self.prior) * math.sqrt(log_nparent/n_parent)
        x = self.W/self.N
        c = math.sqrt((1.5*log_nparent)/self.N)
        return x + c- m 
            

class MCTS_Agent:
    def __init__(self, game, iterations=1000, c=math.sqrt(2), seed=None, radius=None, rollout_type = "random",uct_variant = "standard"):
        """
        game       : Game Object
        iterations : số vòng lặp MCTS cho mỗi nước đi
        c          : const = sqrt(2)
        seed       : đặt seed lặp lại kết quả (để test)
        radius     : None = xét mọi ô trống; số = chỉ xét ô cách quân đã đánh <= radius
        """
        self.game = game
        self.radius = radius
        self.iterations = iterations
        self.c = c
        self.root = None
        self.rollout_type = rollout_type
        self.uct_variant = uct_variant
        if seed is not None:
            random.seed(seed)

    # SELECT - EXPAND - SIMULATE - BACKPROPAGATE
    def _select(self, node):
        """1. Traverse DFS theo UCT từ `node` -> Leaf """
        while not node.is_terminal:
            if self.uct_variant =="pucb":
                if not node.childrens:
                    return node 
                n_parent = node.N +1 
                best_child = max(node.childrens, key= lambda ch : ch.pucb_value(n_parent))

                if node.untried_actions: 
                    best_unseen_p = node.priors[node.untried_actions[-1]]
                    unseen_score = 1.0 - (2.0 / best_unseen_p) * math.sqrt(math.log(n_parent) / n_parent)
                    if unseen_score >= best_child.pucb_value(n_parent):
                        return node 
                node = best_child
            
            else:
                if not node.is_fully_expanded():
                    return node
                node = max(node.childrens, key=lambda child_node: child_node.uct_value(self.c,self.uct_variant))
        return node

    def _expand(self, node):
        """2. Expand 1 new Node from untried actions """
        if node.is_terminal:
            return node
        action = node.untried_actions.pop()
        child_state = self.game.next_state(node.state, action)
        child_node = Node(child_state, parent=node, action=action, game=self.game, radius=self.radius,
                        prior=node.priors.get(action, 1.0),
                        use_pucb=(self.uct_variant == "pucb"))
        node.childrens.append(child_node)
        return child_node

    def _simulate(self, node):
        """3. Simulate a game until end + Return winner/None"""
        if node.is_terminal:
            return node.winner
        if self.rollout_type == "heuristic":
            return heuristic_rollout(self.game, node.state)
        else: # self.rollout_type == "random"
            return self.game.rollout(node.state)

    def _backpropagate(self, node, winner):
        """4. Update W,N from leaf to root"""
        while node is not None:
            node.N += 1
            if winner is None:
                node.W += 0.5
            elif winner == node.parent_player:
                node.W += 1.0
            node = node.parent

    # Combination
    def best_move(self, state):
        """Chạy MCTS từ `state`, return action = (row, col) có số lần thăm lớn nhất."""
        self.root = Node(state, game=self.game, radius=self.radius, use_pucb=(self.uct_variant == "pucb"))
        if self.root.is_terminal:
            raise ValueError("State is terminal")

        for _ in range(self.iterations):
            leaf = self._select(self.root)
            leaf = self._expand(leaf)
            winner = self._simulate(leaf)
            self._backpropagate(leaf, winner)

        best_node = max(self.root.childrens, key=lambda ch: ch.N)
        return best_node.action

    # def root_stats(self):
    #     """Bảng thống kê các con của root: action, N, W, W/N (sắp theo N giảm dần)."""
    #     rows = []
    #     for ch in self.root.childrens:
    #         rows.append({
    #             "action": ch.action,
    #             "N": ch.N,
    #             "W": ch.W,
    #             "W/N": ch.W / ch.N if ch.N else 0.0,
    #         })
    #     return sorted(rows, key=lambda r: r["N"], reverse=True)

