# Paper : Christopher D. Rosin (ISAIM 2010) — "Multi-armed Bandits with Episode Context

# Trực giác (Bài toán quán ăn ngon )

+ UCB/UCT : 
    : Ae đến một thành phố mới có 100 quán ăn ngon và KHÔNG CÓ REVIEW. Vì UCT gán điểm "inf" cho quán chưa ăn lần nào 
        nên ae bắt buộc phải ăn, duyệt qua hết cả 100 quán ăn (kể cả trong 100 quán đó có 99 quán như hạch) rồi mới focus   
        lại những quán ăn ngon đó. Nếu tiền của ae chỉ vừa đủ cho 100 ngày đó thì đã mất 99 ngày BỐC và chỉ có 1 ngày HỐC
        --> quá tốn tiền / tài nguyên 
+ PUCB (Predictor + UCB):
    --> Trước khi ăn quán nào đó, ae đã có review của từng quán (Predictor - P_i) nhằm chấm điểm ưu tiên của từng quán  
        : Quán có review cao (P_i) cao thì được tập trung nguồn lực ăn trước 
        : Quán có review thấp (P_i) thấp thì bị phạt điểm để TẠM BỎ QUA lúc đầu 
        : Nếu bạn ở những quán có P_i thấp hơn đủ lâu , thì trọng số phạt P_i sẽ giảm dần (tiến về 0) , vẫn có cơ hội kiểm  
            chứng lại reivew

    # CÔNG THỨC PUCB(i):
        PUCB(i)  = x_i + c(n_p,n_i) - m(n_p,i)

        Trong đó: 
            + x_i: Exploitation: 
                = W_i/n_i : if n_i > 0
                =    1    : if n_i = 0 (Khi gặp node/ quán mới chưa thử thì đặt độ lạc quan / độ khai khác = 1 --> có thể trử điểm)

            + c(n_p,n_i): Exploration: 
                = sqrt( 3*ln(n_p ) /  2*n_i): if n_i > 0 
                =       0                   : if n_i ==0
                
                * Note: 
                    - Lượt đầu của n_p = 1 ( tránh lối ln(0) )
                    - n_i == 0 để tránh /0 = "inf" --> số hạng phạt m(n_i,i) vô tác dụng 
                    - vì nếu n_i ==0  đây là node/quán mới chưa thử , ta đã set x_i =1 ( tối đa r) nên ko cần explore nữa 
                    - điểm của các node/ quán chưa thử là P_i =  1-m(n_p,i)
            + m(n_p, i): Penalty - Linh hồn của PUCB 
                = (2/P_i) * sqrt( ln(n_p) /  n_p )
                    P_i: xác suất ưu tiên mà bộ dự đoán gán cho nước đi i (action) dựa vào thế cờ hiện tại 
                        --> 5-RULE-HEURISTIC + Softmax

                * Mechanism: 
                    - Nhân tử 2/P_i : Nước ngu có P_i rất nhỏ --> 2/P_i rất lớn , phạt điểm rất nặng --> không bị mở ra 
                        lãng phí lúc đầu 
                    - Nhân tử sqrt( ln(n_p) /  n_p ) : khi tổng số lượt n_p tăng lên "inf" --> 0:
                        + bản chất : lim (x-->0,"inf") ln(x) /x 

                        # Khi n_p nhỏ :
                            --> Phạt nặng , nước ngu ban đầu bị khóa chặt 
                            --> Chỉ có vài nước có P_i cao nhất được mở ra và được dồn tài nguyên tính toán 
                                ( giải quyết loãng tài nguyên tính toán và optimistic trap)

                        # Khi n_p lớn :
                            --> mức phạt dần --> 0 , các nước có P_i được thả theo thứ tự từ P_i cao đến thấp
                            * Nếu predictor đoán đúng : các nước có P_i cao giữ ngôi đầu
                            * Nếu predictor đoán sai ( nước tối ưu lại chứa P_i nhỏ ) , sau khi tính lại PUCB của node này
                                và thấy cao thật , nó sẽ vượt lên chiếm số 1 
                            * Khi n_p lớn PCUB ~ Standard UCB : đảm bảo hội tụ về optimization dù predictor có sai sót 

        (PUCB được tính lại và được chọn lại ở mỗi vòng lặp cho tất cả các con )
        Hệ quả : 
            --> Tại mọi thời điểm N_p, mức phạt của P_i lớn luốn < mức phạt của P_i bé 


        