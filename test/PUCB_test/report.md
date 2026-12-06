# PUCB VS UCB : radius = None, rollout_type = " random ", iteration = 1000 / Case 1
    --> PUCB WINS 

# PUCB VS UCB : radius = 1 , rollout_type = " heuristic", itertaion = 1000 / CASE 2
    --> ~ DRAW

# Intuition for case 2
Vấn đề ở đây khiến pucb + heuristic_rollout ko out trình hẳn là do PUCB đang không ko mở được nhiều nước như Standard
Việc ko mở được nhiều nước do:
- bộ đánh giá predicitor hiện tại quá đơn giản ( đếm len) 
- iterations có thể chưa đủ để kiến PUCB mở các node có P_i nhỏ hơn ( biết đâu nước tối ưu thật lại bị predicitor chấm P_i  nhỏ)
- phạt đang bị nặng ( khiến PUCB ko mở được nút khác)
- nước đầu tiên ( có thể là nước ko tối ưu) nma đánh thắng liên tục khiến wi/ni ~ 1 nên các lớp sau khó ăn 
--> Việc không mở được nước tối ưu khiến heuristic_rollout ko có cơ hội làm việc trong trạng thái bàn cờ ứng với nước tối ưu không được mở đó --> không phát hiện ra nước tối ưu nhất 


# Intuition for case 1 :
+ điểm mạnh của PUCB so với UCB trong trường hợp này ( radius = None) chính là ở việc ưu tiên nhánh cơ cơ hội ngon ăn hơn 
    --> điều này tối quan trọng khi iterations bị giới hạn 
    --> tránh optimistic trap ( Về bản chất UCB luôn tự mình tìm được cách thoát OT nếu iterations --> "inf"), nhưng việc pha
        loãng trận thắng ảo tốn quá nhiều vòng lặp , nên cần phải có radius , PUCB, hoặc win_move để thoát bẫy sớm 
    -->PUCB dùng predictor để lọc các bước/ actions tiềm năng dựa vào P_i ( xác xuất tiên nghiệm) sau đó đầu tư vào những node có P_i lớn ( cơ hội tìm được nước tối ưu ngay và luôn KHÔNG phải là 100% , nhưng có cơ hội cao hơn so với phải
    duyệt hết node con một)
        ==> Vừa tiết kiệm tài nguyên
        ==> Vừa nhanh hơn , vừa cơ hội hơn 

### Vậy để model " PUCB + HEURISTIC_ROLLOUT" tối ưu nhất có thể thì :
_Hàm compute prior phải chí ít khôn >= heuristic rollout_
_Phạt nhẹ hơn cho những Pi thấp , mục tiêu là explore nhiều hơn_




