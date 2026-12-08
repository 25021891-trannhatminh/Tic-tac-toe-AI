# Overall Experimental Results & Analysis (EXP_1 -> EXP_6)

---

# EXP_1 : Standard Minimax vs. Minimax + Alpha-Beta Pruning
Source: `results/exp1_minimax_vs_ab.csv`

+ Setup:
  - Board 3x3 (`win_length = 3`): full search from empty board.
  - Board 10x10 (`win_length = 5`): state after 4 opening moves `(5,5), (5,6), (4,4), (6,6)`, `max_depth` in `{1, 2, 3}`, `radius = 1`, center-first action ordering.

+ Results:
  - 3x3 (full):
    - `Minimax`    : move `(1, 1)` | nodes = 549,945 | pruned = 0.00%  | time = 1.9272s
    - `Alpha-Beta` : move `(1, 1)` | nodes =  11,757 | pruned = 97.86% | time = 0.0471s (40.92x faster)
  - 10x10 (`depth = 1`):
    - `Minimax`    : move `(3, 3)` | nodes = 16 | pruned = 0.00% | time = 0.0031s
    - `Alpha-Beta` : move `(3, 3)` | nodes = 16 | pruned = 0.00% | time = 0.0030s
  - 10x10 (`depth = 2`):
    - `Minimax`    : move `(4, 6)` | nodes = 306 | pruned = 0.00%  | time = 0.0485s
    - `Alpha-Beta` : move `(4, 6)` | nodes = 131 | pruned = 57.19% | time = 0.0226s (2.15x faster)
  - 10x10 (`depth = 3`):
    - `Minimax`    : move `(4, 6)` | nodes = 6,174 | pruned = 0.00%  | time = 0.9584s
    - `Alpha-Beta` : move `(4, 6)` | nodes = 1,212 | pruned = 80.37% | time = 0.1972s (4.86x faster)

+ Reasoning:
  - Alpha-Beta luôn trả về cùng nước đi tối ưu với Minimax thuần, xác nhận việc cắt tỉa không làm sai lệch giá trị Minimax.
  - Ở `depth = 1`, tỷ lệ cắt tỉa bằng 0% (16 vs 16) vì chỉ có 1 tầng MAX tại gốc, chưa có tầng MIN bên dưới để kích hoạt điều kiện `alpha >= beta`.
  - Độ sâu càng tăng, tỷ lệ cắt tỉa càng cao: `0.00% (d=1) -> 57.19% (d=2) -> 80.37% (d=3)` trên 10x10, và đạt `97.86%` trên 3x3 tìm kiếm đầy đủ (nhờ sắp xếp nước đi từ tâm ra ngoài giúp thiết lập cận alpha-beta chặt từ sớm).
  - Dù đã cắt tỉa, số nút trên 10x10 vẫn tăng theo hàm mũ theo độ sâu (`16 -> 131 -> 1,212`), chứng tỏ Minimax khó mở rộng sâu trên bàn lớn -> cần MCTS.

---

# EXP_2 : Proving MCTS Never Loses on 3x3 (vs. Random, Minimax, Alpha-Beta)
Source: `results/exp2_mcts_never_loses.csv`, `results/exp2_not_lose_rate.png`

+ Setup:
  - Board 3x3, `MCTS_Agent` (`c = sqrt(2)`, `rollout_type = "random"`), 50 games/setting with role inversion (25 X, 25 O).
  - `iterations` in `{100, 500, 1000, 2000, 5000}`.

+ Results:
  - vs `Random` (50 games):
    - iter =  100 : W=46 D=3 L=1 | not_lose =  98.0% | 0.0016s/move
    - iter =  500 : W=49 D=1 L=0 | not_lose = 100.0% | 0.0146s/move
    - iter = 1000 : W=49 D=1 L=0 | not_lose = 100.0% | 0.0295s/move
    - iter = 2000 : W=48 D=2 L=0 | not_lose = 100.0% | 0.0466s/move
    - iter = 5000 : W=47 D=3 L=0 | not_lose = 100.0% | 0.0972s/move
  - vs `Minimax` (50 games):
    - iter =  100 : W=0 D=44 L=6 | not_lose =  88.0% | 0.0027s/move
    - iter =  500 : W=0 D=47 L=3 | not_lose =  94.0% | 0.0106s/move
    - iter = 1000 : W=0 D=50 L=0 | not_lose = 100.0% | 0.0183s/move
    - iter = 2000 : W=0 D=50 L=0 | not_lose = 100.0% | 0.0200s/move
    - iter = 5000 : W=0 D=50 L=0 | not_lose = 100.0% | 0.0537s/move
  - vs `Alpha-Beta` (50 games):
    - iter =  100 : W=0 D=44 L=6 | not_lose =  88.0% | 0.0015s/move
    - iter =  500 : W=0 D=47 L=3 | not_lose =  94.0% | 0.0058s/move
    - iter = 1000 : W=0 D=50 L=0 | not_lose = 100.0% | 0.0109s/move
    - iter = 2000 : W=0 D=50 L=0 | not_lose = 100.0% | 0.0198s/move
    - iter = 5000 : W=0 D=50 L=0 | not_lose = 100.0% | 0.0445s/move

+ Reasoning:
  - Ở ngân sách thấp (`100`, `500` iterations), nhiễu từ rollout ngẫu nhiên khiến MCTS vẫn sai sót một vài nước và thua 6/50 (12%) -> 3/50 (6%) trước đối thủ hoàn hảo Minimax/Alpha-Beta.
  - Từ mốc `iterations >= 1000`, MCTS hội tụ về chiến thuật tối ưu, đạt `0` trận thua tuyệt đối (50/50 hòa Minimax & Alpha-Beta; 100% không thua Random).
  - Kết quả của MCTS trước `Minimax` và `Alpha-Beta` trùng khớp 100% ở mọi mốc iterations (`44D-6L`, `47D-3L`, `50D-0L`), khẳng định hai đối thủ có cùng chính sách tối ưu.
  - Không có trận nào MCTS thắng Minimax (`W=0`) vì 3x3 là trò chơi hòa tối ưu.

---

# EXP_3 : Investigating Exploration Constant (c) and Iterations of MCTS
Source: `results/exp3_c_iterations.csv`, `results/exp3_c_vs_iterations.png`

+ Setup:
  - Board 10x10 (`radius = 1`, `rollout_type = "random"`), 50 games/setting with role inversion.
  - `c` in `{0.5, 1.0, 1.4, 2.0}` x `iterations` in `{100, 500, 1000, 2000, 5000}`.
  - Fixed opponent: `MCTS_Baseline` (`iterations = 500`, `c = 1.4`, `radius = 1`, `rollout_type = "random"`).

+ Results (Win Rate vs. Baseline):
  - `c = 0.5` : 100 -> 24.0% (12W) | 500 -> 54.0% (27W) | 1000 -> 76.0% (38W) | 2000 -> 94.0% (47W) | 5000 ->  96.0% (48W)
  - `c = 1.0` : 100 -> 16.0% ( 8W) | 500 -> 68.0% (34W) | 1000 -> 70.0% (35W) | 2000 -> 82.0% (41W) | 5000 ->  92.0% (46W)
  - `c = 1.4` : 100 ->  8.0% ( 4W) | 500 -> 52.0% (26W) | 1000 -> 70.0% (35W) | 2000 -> 84.0% (42W) | 5000 -> 100.0% (50W)
  - `c = 2.0` : 100 -> 16.0% ( 8W) | 500 -> 44.0% (22W) | 1000 -> 76.0% (38W) | 2000 -> 72.0% (36W) | 5000 ->  94.0% (47W)
  - Average time/move (tất cả các giá trị c tương đương nhau): `~0.018s (100) -> ~0.087s (500) -> ~0.168s (1000) -> ~0.326s (2000) -> ~0.80s (5000)`.

+ Reasoning:
  - Tăng `iterations` làm tăng tỷ lệ thắng rõ rệt ở mọi giá trị `c` (từ 8%-24% ở 100 vòng lên 92%-100% ở 5000 vòng). Tại `(c = 1.4, iter = 500)` (giống hệt baseline), win rate là 52.0% (26W-24L), đúng sát mốc cân bằng 50%.
  - Ở ngân sách nhỏ - trung bình (`100` và `2000` vòng), `c = 0.5` dẫn đầu (`24%`, `94%`) vì giảm khám phá, tập trung khai thác sớm nhanh hơn khi số vòng còn ít.
  - Ở ngân sách lớn (`5000` vòng), giá trị lý thuyết `c = 1.4` (~ `sqrt(2)`) đạt đỉnh `100.0%` (50/50) vì đủ vòng lặp để phát huy cân bằng khám phá - khai thác tối ưu mà không bị kẹt nghiệm cục bộ.
  - `c = 2.0` khám phá quá mức, phân tán lượt thăm vào các nhánh yếu nên kém ổn định ở vùng giữa (`44%` ở 500 vòng, tăng lên `76%` ở 1000 vòng, tụt xuống `72%` ở 2000 vòng).
  - Thời gian chạy tăng tuyến tính theo `iterations` và không phụ thuộc vào `c`.

---

# EXP_4 : Investigating Root Statistics (W, N, W/N) and max N vs. max W/N
Source: `results/exp4_root_stats_3x3.csv`, `results/exp4_root_stats_10x10.csv`, `results/exp4_max_n_vs_max_wn.csv`

+ Results - Part A (Root Statistics, `iterations = 1000`, `seed = 42`):
  - Board 3x3 (X played corner `(0, 0)`, O to move):
    - `(1, 1)` : W = 161.0 | N = 358 | W/N = 0.4497  (nước tối ưu - 35.8% tổng lượt thăm, gấp ~3x nhánh thứ 2)
    - `(2, 0)` : W =  36.5 | N = 120 | W/N = 0.3042
    - `(2, 2)` : W =  35.5 | N = 118 | W/N = 0.3008
    - `(0, 2)` : W =  31.5 | N = 109 | W/N = 0.2890
    - `(1, 2)` : W =  20.5 | N =  85 | W/N = 0.2412
    - `(1, 0)` : W =  18.0 | N =  79 | W/N = 0.2278
    - `(0, 1)` : W =  12.5 | N =  66 | W/N = 0.1894
    - `(2, 1)` : W =  12.0 | N =  65 | W/N = 0.1846
  - Board 10x10 (after 5 opening moves, `radius = 1`, `rollout_type = "heuristic"`, top 5/16 children):
    - `(4, 6)` : W = 66.5 | N = 124 | W/N = 0.5363
    - `(7, 6)` : W = 38.0 | N =  83 | W/N = 0.4578
    - `(3, 6)` : W = 30.5 | N =  71 | W/N = 0.4296
    - `(6, 5)` : W = 29.0 | N =  69 | W/N = 0.4203
    - `(6, 4)` : W = 25.0 | N =  63 | W/N = 0.3968

+ Results - Part B (Head-to-head `max N` vs. `max W/N`):
  - Board 10x10 (`iterations = 500`, `rollout_type = "random"`, 50 games):
    - `max N` (Robust Child) : 24 wins (48.0%)
    - `max W/N` (Max Child)  : 26 wins (52.0%)
    - Draws                  : 0

+ Reasoning:
  - Tại nút gốc, UCT tự động dồn ngân sách vào nước tối ưu: trên 3x3, ô tâm `(1, 1)` nhận 358/1000 vòng (gấp ~3x con thứ hai); trên 10x10, `(4, 6)` nhận 124 vòng (vượt xa 83 vòng của `(7, 6)`).
  - Trong thực nghiệm 50 ván (`24` vs `26`), sai số ngẫu nhiên của 50 ván là `sqrt(0.25 / 50) = 7.1%` (~3.5 ván), nên chênh lệch 2 ván không có ý nghĩa thống kê. Hơn nữa với `c = sqrt(2)` và số nhánh nhỏ, mọi con đều đạt `N >= 42` nên `argmax(N)` và `argmax(W/N)` trùng nhau ở đa số lượt đi.
  - Về mặt lý thuyết, vẫn bắt buộc chọn `max N` vì phương sai của `W/N` là `p*(1 - p) / N`: khi gặp tình huống biên có nhánh ít thăm (`N = 1` hoặc `2`) ăn may `W/N = 1.0`, `max W/N` sẽ chọn nhầm ngay, còn `max N` miễn nhiễm vì phản ánh sự đồng thuận dài hạn của UCT.
+ Solution: 
  - Tăng iterations không tạo khoảng cách giữa max N và max W/N mà khiến cả hai cùng hội tụ về nước tối ưu. Ta luôn chọn max N làm mặc định vì nó bằng max W/N khi iterations dồi dào, nhưng an toàn hơn hẳn khi iterations eo hẹp hoặc số nhánh quá lớn.

---

# EXP_5 : MCTS (Random Rollout) vs. MCTS (Heuristic_OPTIMAL Rollout)
Source: `results/exp5_rollout_comparison.csv`, `results/exp5_rollout_comparison.png`

+ Setup:
  - Board 10x10 (`radius = 1`), 50 games/setting with role inversion (25 X, 25 O).
  - `MCTS (heuristic_rollout_OPTIMAL)` vs. `MCTS (random rollout)` at `iterations` in `{500, 1000}`.
  - `heuristic_rollout_OPTIMAL`: ưu tiên 5 bậc (thắng ngay -> chặn thắng ngay -> tạo 4 mở 2 đầu -> chặn 3 mở 2 đầu -> ngẫu nhiên trong frontier) + `O(1)` swap-remove frontier + đếm trực tiếp 1 hướng.

+ Results:
  - `iterations = 500`:
    - `Heuristic` : 44 wins (88.0%) | avg_time = 0.2124s/move
    - `Random`    :  5 wins (10.0%) | avg_time = 0.0947s/move
    - Draws       :  1 (2.0%)       | avg_moves = 17.80
  - `iterations = 1000`:
    - `Heuristic` : 45 wins (90.0%) | avg_time = 0.3442s/move
    - `Random`    :  5 wins (10.0%) | avg_time = 0.1582s/move
    - Draws       :  0 (0.0%)       | avg_moves = 15.68

+ Reasoning:
  - Trên bàn 10x10, rollout ngẫu nhiên quá nhiễu (phần lớn ván mô phỏng kết thúc bằng các nước vô nghĩa), trong khi `heuristic_rollout_OPTIMAL` mô phỏng sát ván cờ thật (biết dứt điểm chuỗi 4 và chặn chuỗi 3 mở 2 đầu) -> tín hiệu `W/N` sắc nét hơn hẳn -> thắng áp đảo `88% - 90%` và kết thúc ván sớm hơn (`15.68` nước).
  - Nhờ tối ưu `frontier` O(1) và đếm 1 hướng, chi phí thời gian của `heuristic` chỉ gấp `2.18x - 2.24x` so với `random` (`0.344s` vs `0.158s`), hoàn toàn khả thi cho thực nghiệm.
  - Ghi nhận từ tiến độ 25 ván đầu vs 25 ván sau: khi `Heuristic` đi X trước, thắng 25/25 (500 iters) và 24/25 (1000 iters); hầu hết các trận thua của `Heuristic` xảy ra khi đổi vai cho `Random` đi X trước -> chứng minh lợi thế đi trước rất lớn trong cờ 5 quân.
  - Bài học lý thuyết: `heuristic_rollout` chính là tiền thân của `Value Network` (đánh giá chính xác giá trị nút lá với ít vòng lặp hơn).

---

# EXP_6 : Investigating UCT Variants & PUCB (Ablation + 2x2 Matrix)
Source: `results/exp6a_uct_ablation.csv`, `results/exp6a_uct_ablation.png`, `results/exp6b_pucb_2x2.csv`, `results/exp6b_pucb_2x2.png`

## 6A. Ablation UCT (`no_sqrt` vs. `standard`, `no_ln` vs. `standard`)
+ Setup: Board 10x10, `iterations = 1000`, `radius = 1`, `rollout_type = "random"`, 50 games/pair with role inversion.
+ Formula comparison:
  - `standard` : `W/N + c * sqrt(ln(N_p) / N)`
  - `no_sqrt`  : `W/N + c * (ln(N_p) / N)`
  - `no_ln`    : `W/N + c * sqrt(N_p / N)`

+ Results:
  - `no_sqrt` vs `standard` : 27W - 0D - 23L (`54.0%` vs `46.0%`) | avg_expanded = 17.40 vs 17.73 | time = 0.231s vs 0.228s
  - `no_ln`   vs `standard` : 21W - 0D - 29L (`42.0%` vs `58.0%`) | avg_expanded = 17.43 vs 17.07 | time = 0.154s vs 0.153s

+ Reasoning (6A):
  - `no_ln` thua rõ rệt (`42%` vs `58%`): khi bỏ `ln()`, tử số tăng theo `sqrt(N_p)` thay vì `sqrt(ln(N_p))` (tại `N_p = 1000`: `sqrt(1000) = 31.6` gấp ~12x `sqrt(ln(1000)) = 2.63`) -> số hạng khám phá phình quá lớn -> khám phá quá mức, loãng lượt thăm vào các nước kém.
  - `no_sqrt` gần ngang / nhỉnh nhẹ ở 1000 vòng (`54%` vs `46%`, chênh 2 ván trong ngưỡng nhiễu): bỏ `sqrt()` làm số hạng khám phá giảm nhanh theo `1/N` thay vì `1/sqrt(N)` -> hiệu ứng giảm khám phá, khai thác sớm (tương tự `c = 0.5` ở EXP_3 khi ngân sách còn nhỏ). Tuy nhiên về lý thuyết, `no_sqrt` mất đảm bảo cân bằng khám phá dài hạn khi `N -> infinity`.

---

## 6B. PUCB vs. Standard UCT (2x2 Matrix: `radius` x `rollout_type`)
+ Setup: Board 10x10, `iterations = 1000`, 50 games/setting with role inversion.
+ PUCB formula (Rosin, 2010): `x_i + sqrt(1.5 * ln(N_p) / N_i) - (2.0 / P_i) * sqrt(ln(N_p) / N_p)`.

+ Results:
  1. `radius = None`, `rollout = "random"` (# Module baseline):
     - `PUCB` vs `Standard` : 49W - 0D -  1L (`98.0%` vs ` 2.0%`) | expanded = 1.76 vs 94.26 | time = 0.0759s vs 0.2204s (2.9x faster)
  2. `radius = 1`, `rollout = "random"` (# Rollout_type affects with radius):
     - `PUCB` vs `Standard` : 43W - 0D -  7L (`86.0%` vs `14.0%`) | expanded = 2.11 vs 16.96 | time = 0.0534s vs 0.1486s (2.8x faster)
  3. `radius = 1`, `rollout = "heuristic"` (# Radius affects):
     - `PUCB` vs `Standard` : 17W - 0D - 33L (`34.0%` vs `66.0%`) | expanded = 1.96 vs 21.60 | time = 0.1410s vs 0.5813s (4.1x faster)
  4. `radius = None`, `rollout = "heuristic"` (# Rollout_type affects with None radius):
     - `PUCB` vs `Standard` : 47W - 0D -  3L (`94.0%` vs ` 6.0%`) | expanded = 1.79 vs 93.95 | time = 0.1570s vs 0.6173s (3.9x faster)

+ Comparison with Theory Expectations & Reasoning (6B):
  - Case 1 (`radius = None, random`) -> `PUCB` thắng 98.0% (khớp kỳ vọng):
    Standard UCT phải mở trung bình `94.26` con tại gốc -> tốn gần 10% ngân sách ở tầng 1 và cây rất nông. PUCB chỉ mở `1.76` con (giảm 53x độ rộng), đào sâu hơn và chạy nhanh hơn 2.9x. Xác nhận cận Regret `O((1 / P_*) * sqrt(n * ln(n)))` không phụ thuộc tổng số nhánh `K`.
  - Case 4 (`radius = None, heuristic`) -> `PUCB` thắng 94.0% (khớp kỳ vọng):
    Kể cả khi cả 2 bên đều có `heuristic` v2 mạnh, độ phân nhánh quá lớn (`93.95` con) vẫn khiến Standard UCT bị ngợp, trong khi PUCB chỉ mở `1.79` con và nhanh hơn 3.9x -> PUCB vẫn áp đảo hoàn toàn.
  - Case 2 (`radius = 1, random`) -> `PUCB` thắng 86.0% (khớp kỳ vọng):
    Dù `radius = 1` đã giảm nhánh của Standard xuống còn `16.96` con, `random` rollout quá nhiễu khiến Standard không tách được nước tốt; trong khi PUCB có `compute_prior` dẫn đường thẳng vào nước công/thủ (`2.11` con, nhanh hơn 2.8x) -> chứng minh chỉ thu hẹp `radius` là chưa đủ khi rollout còn nhiễu.
  - Case 3 (`radius = 1, heuristic`) -> `Standard UCT` thắng ngược 66.0% vs 34.0% (mạnh hơn kỳ vọng ~Draw - phát hiện quan trọng nhất!):
    Đây là minh chứng rõ ràng cho hiện tượng `Prior Bias / Over-pruning`:
    - `radius = 1` đã giảm độ rộng của Standard xuống `21.60` con (chỉ tốn ~2% ngân sách mở tầng 1), kết hợp `heuristic` v2 cực sắc (biết bắt chuỗi 3 mở 2 đầu) -> Standard kiểm tra đủ cả ~22 con mà không bao giờ bỏ sót nước phòng thủ tối ưu.
    - Ngược lại, PUCB với hệ số phạt `c_p = 2.0` khóa quá chặt: chỉ mở trung bình `1.96` con/gốc (chưa tới 2 nước mỗi lượt!). Do `compute_prior` hiện tại chỉ đếm độ dài chuỗi (`line_score`), chưa phân biệt mở 2 đầu vs bị chặn 1 đầu, nên hễ nước phòng thủ tối ưu rơi xuống hạng #3 trở xuống là PUCB bị khóa cứng không mở tới (thêm hiệu ứng nước đầu tiên thắng liên tục làm `W/N ~ 1` càng đè chết các nước sau).
    - Đổi lại, PUCB vẫn chạy nhanh hơn Standard tới 4.1x (`0.141s` vs `0.581s`/move).
    - Hướng cải thiện: nới lỏng `c_p` (vd `0.5`) / tăng `temperature` Softmax, hoặc nâng cấp Predictor (`compute_prior` biết đếm số đầu mở / thay bằng `Policy Network` như trong AlphaZero).
