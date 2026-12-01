# TRACNG PUCB from scratch 
Iteration_1
+ Khởi tạo root ban đầu 
    --> Ngay từ bước này PUCB ALGORITHM đã tính được các P_i ( xác suất ưu tiên ) của các node con ( hình thành khi node
    cha đi theo untried_actions) , các P_i này được sắp xếp theo thứ tự từ bé đến lớn : P_i cao nhất nằm ở cuối 
    --> root hiện tại chưa có con
+ _select đầu tiên trả về root () do root ban đầu chưa có con 
+ _expand đầu tiên pop ra giá trị cuối cùng ở untried_actions (giá trị có P_i cao nhất) 
    --> tạo node child ứng với state sau khi node cha đi theo action mới được pop ra đó 
    --> append child vào list children của root 
    ==> hiện tại children của root = 1 con 
+ rollout --> backpropagation 

Iteration_2
+ root hiện tại đã có 1 con sau iteration thứ 1 
+ đến iteration này thì update root.N : +1 
+ best child hiện tại của root là Node con mới thành lập ở iteration 1 ( gọi là A) , gán A = best child 
+ Nhận thấy root còn untried_actions , tính toán điểm tối đa của action chưa được khám phá còn lại :
    best_unseen_p --> unseen_score
+ so sánh unseen_score với best_child_pucb_value hiện tại :
    nếu unseen > best hiện tại : nghĩa là trong đống chưa khai thác có 1 tiềm năng có điểm pucb lớn hơn hiện tại (>A)
    --> break 
+ _expand : thực hiện exploration = cách pop() ra chính action có P_i tối đa đó ,tạo node child ứng với action này 
    thêm node child này vào tập con của root
+ rollout --> backpropagation 

Itertaion_3
+ root hiện tại đã có 2 con : A và B
+ cập nhật best_child (dựa vào pucb_value), best_child = B ()
+ so sánh unseen_score với best_child hiện tại 
+ ... Tương tự như 2 iteration đầu

    # CHỈ CẦN 1 CON ĐÃ MỞ THẲNG ĐIỂM UNSEEN_SCORE THÌ ĐI THẲNG XUỐNG TẦNG TIẾP THEO 


