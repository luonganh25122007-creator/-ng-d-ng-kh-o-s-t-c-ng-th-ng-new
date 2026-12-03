# Ứng dụng Khảo sát và Phân tích Mức độ Căng thẳng của Học sinh

## Cài đặt và chạy

Mở PowerShell tại thư mục dự án:

```powershell
python -m pip install -r requirements.txt
$env:ADMIN_PASSWORD = "mat-khau-quan-tri"
python -m streamlit run app.py
```

Nếu không đặt `ADMIN_PASSWORD`, tab **Quản lý** sẽ bị khóa. Hãy dùng mật khẩu
riêng, không chia sẻ mật khẩu cho học sinh và không đưa mật khẩu vào mã nguồn.

## Khảo sát và cách tính điểm

Biểu mẫu gồm 15 câu thuộc bốn nhóm: áp lực học tập, kỳ vọng và áp lực xã hội,
cảm xúc và khả năng kiểm soát, biểu hiện thể chất và sinh hoạt. Tất cả câu hỏi
dùng chung thang Likert 1–5; tổng điểm nằm trong khoảng 15–75. Ứng dụng lưu
điểm nhóm lần lượt ở các cột `Diem_HocTap`, `Diem_KyVong`, `Diem_CamXuc`,
`Diem_TheChat` và tổng điểm ở `Tong_Diem`.

Các khoảng điểm tham khảo: 15–30 (thấp), 31–48 (trung bình), 49–62 (cao) và
63–75 (rất cao). Biểu mẫu này phục vụ tự đánh giá, không phải công cụ chẩn đoán
hay bản PSS/ERQ đã được thẩm định.

Phần kết quả hiển thị lời khuyên theo mức tổng điểm và theo nhóm có điểm trung
bình cao nhất; nếu nhiều nhóm đồng hạng, ứng dụng hiển thị lời khuyên cho tất cả
các nhóm đó. Bảng phân tích liệt kê điểm và điểm trung bình của cả bốn nhóm.

## Dữ liệu và quyền riêng tư

Kết quả được lưu trong `stress_data.csv` cạnh `app.py`. Tệp này chứa họ tên/mã
số, lớp và câu trả lời khảo sát; chỉ nên lưu trên máy được nhà trường cho phép,
giới hạn người truy cập và tuân thủ quy định bảo vệ dữ liệu của nhà trường.
Không đưa CSV lên kho mã nguồn hoặc chia sẻ công khai. Tệp CSV không được mã hóa
bởi ứng dụng. Các bản ghi từ biểu mẫu 6 câu cũ được giữ lại trong CSV nhưng
không được tính chung vào thống kê của biểu mẫu 15 câu.

Đây là khảo sát tham khảo, không chẩn đoán sức khỏe. Học sinh cần trao đổi với
người lớn đáng tin cậy hoặc nhân viên tư vấn khi gặp khó khăn; trường hợp không
an toàn cần báo ngay cho người lớn ở gần và dịch vụ khẩn cấp tại địa phương.
