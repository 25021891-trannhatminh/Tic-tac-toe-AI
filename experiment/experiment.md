# Danh sách thí nghiệm: 
EXP_1 : Standard MiniMax, MiniMax + Alpha-Beta Pruning 
EXP_2 : Proving MCTS --> never loses (comparing to Standard/Optimized Minimax)
EXP_3 : Investigating c (Exploration Constant) ,iterations of MCTS 
EXP_4 : Investigating W/N , N (win_rate, visits)
EXP_5 : Investigating MCTS(10x10,iterations =1000\5000,radius = 1) with 50 games + role inversion
    + MCTS(Random) vs MCTS(Heuristic_OPTIMAL)
    
EXP_6 : Investigating variants ,optimal_type : 
    +Ablation UCT : 
        - no_sqrt vs standard 
        - no_ln vs standard 
    + PUCB vs Standard UCB: 
        1- radius = None, rollout = "random"                 # Module

        2- radius = 1, rollout = "random"                    # Rollout_type affects with radius
            (Cả PUCB và UCB đều tiếp cận được những actions quanh những điểm đã đánh với radius = 1)
            (Rollout type ảnh hưởng đến việc chọn lọc những nước đi tối ưu)

        3- radius = 1, rollout = "heuristic"                 # Radius affects
            (Khi rollout = heuristic, 2 agents đều biết cách đánh tối ưu nhất trong quá trình simulation)
            (Kết quả ảnh hưởng bởi radius, càng nhiều node con ngon được duyệt qua càng "cơ hội")

        4- radius = None , rollout_type = "heuristic"        # Rollout_type affects with None radius
            (Bonus thêm của trường hợp số 3 khi chọn actions randomly) 

            #Theory Expectations : 
                - Mod : PUCB wins 
                - Rollout_type affects with radius: PUCB wins
                - Radius affects : ~Draw (Radius is efficient as PUCB Investing)
                - Rollout_type affects with None radius : PUCB wins