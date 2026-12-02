import math
def compute_prior(game,state,actions,temperature = 1):
    board, player = state 
    size, win_length = game.size, game.win_length 
    DIRECTIONS = game.DIRECTIONS 
    mid = (size-1)/2 

    #Return best_length of all 4 DIRECTIONS when player does (row,col)
    def line_score(row,col,player):
        best = 0 
        for diff_r , diff_c in DIRECTIONS:
            count = 1

            near_r, near_c = row + diff_r , col + diff_c 
            while 0 <= near_r < size and 0 <= near_c < size and board[near_r][near_c] == player : 
                count += 1 
                near_r += diff_r
                near_c += diff_c

            near_r_2 , near_c_2 = row - diff_r  , col- diff_c 
            while 0 <= near_r_2  < size and  0 <= near_c_2 < size and board[near_r_2][near_c_2] == player: 
                count +=1 
                near_r_2 -= diff_r
                near_c_2 -= diff_c

            if count >= best : 
                best = count 
        return best 

    scores =[]
    for row , col in actions: 
        player_len = line_score(row,col,player)
        opponent_len = line_score(row,col,-player)
        # WIN NOW --> BLOCK WIN NOW OF OPPONENT --> CONCATERNATING/ BLOCK OPPONENT CONCATERNATING --> NEAR CENTRE 
        score = 0 
        if player_len >= win_length:
            score += 10 
        elif opponent_len >= win_length:
            score += 8 
        else :
            score += 1.5 * player_len + 1.2  * opponent_len
        #Manhattan
        score -= 0.05 * (abs(row-mid) + abs(col-mid))
        scores.append(score)

    #Softmax-Scaling
    max_score = max(scores)
    exps =[math.exp((score - max_score)/temperature) for score in scores]
    total = sum(exps)
    return {act : exp/total for act,exp in zip(actions,exps)}

    