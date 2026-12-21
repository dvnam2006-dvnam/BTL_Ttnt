# KNN dự đoán điểm học phần • Phiên bản 2

Giải nén tất cả. Trong VS Code mở File → Open Folder → KNN_HocPhan_V2. Chọn Python 3.12 có Tcl/Tk, mở Terminal, chạy python main.py. Nếu chỉ cần dòng lệnh, chạy python demo.py. Không cần cài thêm thư viện ngoài. Chạy python -m unittest discover -v để kiểm thử.

## Quy trình

1. Chọn học phần, nhập Năm học dạng 2026–2027 hoặc 2026, học kỳ, TX1, TX2, số tiết nghỉ và GPA hệ 4 trước khi có điểm học phần.
2. Chưa biết điểm thi thì để trống Điểm thi của bạn. Bấm Dự đoán và lưu. Khi đủ mẫu, lịch sử dự đoán lưu trong data/lich_su.db. Điểm dự đoán không được dùng để huấn luyện.
3. Khi biết điểm thi thật, nhập lại đúng hồ sơ, điền Điểm thi của bạn và bấm Dự đoán và lưu. Chương trình dự đoán trước, sau đó lưu kết quả thật vào data/nguoi_dung.csv. Không nhập điểm giả định vào ô này. Kể cả khi chưa đủ K hồ sơ, vẫn lưu được điểm thật của sinh viên đủ điều kiện.
4. Mã ẩn danh có thể để trống để chương trình tự tạo. Ghi nhớ mã và dùng lại khi quay lại để tránh tự so sánh. Không dùng tên, mã sinh viên thật hay thông tin liên hệ. Cùng mã, môn và kỳ chỉ lưu một dòng. Nếu điểm nhập lại khác, chương trình giữ dòng cũ và báo lỗi. Không tự đổi mã để ghi nhiều bản của cùng một người.
5. Bấm Người dùng tiếp theo để xóa mã và các thông tin đã nhập. Chương trình đọc lại CSV mỗi lần dự đoán. Điểm thật đã lưu của người khác cùng môn từ các kỳ trước hoặc cùng kỳ được xét. Kỳ tương lai bị loại. Chọn Chỉ kỳ trước gần nhất để bỏ dữ liệu cùng kỳ. Có trong tập tham khảo không đồng nghĩa với việc luôn xuất hiện trong K hồ sơ gần nhất.
6. Thẻ Dữ liệu → Chỉ điểm thật dùng riêng CSV người dùng. Khi có ít hồ sơ, giảm K. Chọn Mẫu + điểm thật để trở về chế độ mặc định. Thẻ So sánh sinh viên cho biết chênh lệch điểm của bạn với từng láng giềng. Số d càng nhỏ, hai hồ sơ càng giống.
7. Để bảo đảm đánh giá theo thời gian, thẻ Đánh giá chỉ sử dụng các kỳ trước. Cần ít nhất 3 kỳ có dữ liệu. Nút Áp dụng K trả về cấu hình được chọn và xóa ô điểm thi để tránh ghi nhầm.

## Lưu trữ

Chỉ những người sử dụng cùng tệp CSV trên máy mới thấy dữ liệu chung. Mỗi bản giải nén có tệp riêng. Không tự đồng bộ qua mạng. Người có quyền truy cập thư mục có thể đọc CSV và lịch sử. Chỉ nhập dữ liệu được phép chia sẻ. Không đóng gói tệp chứa điểm riêng tư để nộp bài.

Tệp mẫu data/khoa_truoc.csv có 900 hồ sơ giả lập. Chạy tao_mau.py chỉ tạo lại dữ liệu mẫu. Các CSV nhập ngoài dùng UTF-8 và cột như tệp mẫu. Cột nam_bat_dau lưu năm đầu, ví dụ 2026 cho năm học 2026–2027. Mở CSV chỉ thay nguồn tham khảo cho phiên hiện tại. Điểm thực tế luôn được ghi vào data/nguoi_dung.csv. KNN lưu mẫu và tính lại khoảng cách khi có yêu cầu, không phải huấn luyện lại một tệp mô hình.

## Quy ước bài tập

TX1 và TX2 mỗi điểm chiếm 15%, thi chiếm 70%. Nghỉ trên 12 tiết không đủ điều kiện. Tổng từ 4,00 là qua. Xét tổng chưa làm tròn. Các mốc điểm thi tối thiểu được xét theo bước 0,1. GPA và số tiết nghỉ tham gia tính độ tương đồng. Quy tắc này chỉ dùng trong phạm vi bài tập.
