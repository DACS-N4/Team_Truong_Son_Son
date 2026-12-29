# Đặc tả dữ liệu tích hợp v1

## API có thể gọi ngay

| Phương thức | Đường dẫn | Kết quả |
|---|---|---|
| GET | /api/v1/skills | Phiên bản từ điển và mảng kỹ năng |
| GET | /api/v1/cvs | Danh sách phiên bản CV mẫu |
| GET | /api/v1/jobs | Danh sách phiên bản JD mẫu |
| POST | /api/v1/analyses | Trả 201 và một phân tích mới theo hai mã phiên bản |
| GET | /api/v1/analyses/{analysis_id} | Trả bản đã lưu, không tính lại |

Trả 404 nếu mã không tồn tại và 422 nếu yêu cầu POST thiếu trường hoặc có trường thừa. Dữ liệu mẫu nạp từ tệp sai quy ước sẽ khiến máy chủ dừng khi khởi động để nhóm sửa tại nguồn. Mở /docs để thử, hoặc dùng PowerShell từ thư mục gốc khi API đã chạy.

```powershell
$body = Get-Content -Raw -Encoding UTF8 contracts/examples/request.json
$r = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/analyses -Body $body -ContentType application/json
$r.items | Select-Object requirement_id, status, reason
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/analyses/$($r.analysis_id)"
```

## Dữ liệu và quy tắc

| Trường | Bên ghi | Ý nghĩa |
|---|---|---|
| schema_version | Cả ba | Chuỗi 1.0. Đổi cấu trúc không tương thích cần kế hoạch chuyển phiên bản. |
| cv_version_id, jd_version_id | TV1, TV2 | Mã bất biến cho từng phiên bản. Sửa nội dung thì cấp mã mới. |
| experience_months | TV1 | Số tháng đã gộp trùng phù hợp với phạm vi xét. 0 là đã xác nhận chưa có kinh nghiệm, null là chưa rõ. Không tự tính đồ án thành thời gian đi làm. |
| evidence | TV1 | Một dẫn chứng cho một kỹ năng. Cùng câu có thể sinh nhiều dòng với mã dẫn chứng khác nhau. |
| source, confirmed | TV1 | project, work, education hoặc self_report. Chỉ ba nguồn đầu đã được ứng viên xác nhận mới đủ cho quy tắc demo. Xác nhận của ứng viên không phải xác minh độc lập. |
| confirmed_missing | TV1 | Mã kỹ năng ứng viên xác nhận chưa biết. Thiếu câu trong CV chưa đủ để điền vào đây. |
| min_experience_months | TV2 | Số tháng yêu cầu. null khi không có ngưỡng xác định. Giữ riêng ca mâu thuẫn để người đọc rà soát. |
| kind | TV2 | required là bắt buộc, preferred là ưu tiên, excluded ghi nhận phủ định. |
| any_of | TV2 | Các lựa chọn thay thế trong cùng yêu cầu. “Java hoặc Kotlin” là một dòng. “Java và SQL” tách hai dòng. |
| quote | TV1, TV2 | Giữ đúng câu gốc trong tài liệu tương ứng. Không tự suy ra bằng chứng SQL từ tên MySQL. |
| rules_version, dictionary_version | TV3 | Phiên bản quy tắc và danh mục dùng khi đối chiếu. |
| items | TV3 | Mỗi dòng chứa lại yêu cầu gốc, trạng thái, lý do và danh sách dẫn chứng. |
| experience_gap_months | TV3 | max(0, yêu cầu trừ kinh nghiệm) khi có cả hai số. Trả null nếu một đầu vào chưa xác định. |

## Thứ tự xử lý một yêu cầu

1. Nếu kind là excluded, trả excluded và bỏ qua khi đếm.
2. Nếu có ít nhất một phương án có dẫn chứng hợp lệ, trả met. Một nhóm chỉ đóng góp một lần.
3. Nếu mọi lựa chọn đều nằm trong confirmed_missing, trả missing.
4. Các trường hợp còn lại trả unknown và yêu cầu người dùng xác nhận. Chỉ một lựa chọn chưa biết trong nhóm còn mơ hồ cũng chưa đủ để kết luận thiếu cả nhóm.

Tỷ lệ bằng 100 × required_met / required_total, làm tròn một chữ số thập phân. Mẫu số tính các nhóm bắt buộc, kể cả nhóm chưa rõ. Không có nhóm bắt buộc thì trả null. Ngoại ngữ, thâm niên và bằng cấp chưa tham gia tỷ lệ này. Chưa hỗ trợ mệnh đề phức tạp như “A hoặc (B và C)”. TV2 giữ câu gốc và đưa vào danh sách rà soát riêng.

## Quy trình thay đổi an toàn cho cả nhóm

- Khi thử thêm dữ liệu, sao chép ví dụ gần nhất, dùng mã phiên bản mới và giữ nguyên tệp đối chứng. Chỉ dùng nội dung giả.
- Khi thêm bí danh, chạy kiểm thử xung đột và cập nhật phiên bản từ điển. Giữ lại các phiên bản trước trong Git.
- Trình kiểm tra Python kiểm tra cả mã từ điển, trùng nhóm và mâu thuẫn giữa dẫn chứng với danh sách kỹ năng thiếu. JSON Schema riêng lẻ chỉ kiểm tra cấu trúc cơ bản.
- Sau khi thay đổi được thống nhất, sinh lại tệp theo README, kiểm tra phần chênh lệch của analysis.json rồi chạy lại toàn bộ kiểm thử. Giữ thay đổi liên quan trong cùng Pull Request.
- Trước khi dùng dữ liệu thật, tách quyền theo người dùng, giới hạn truy vấn theo chủ sở hữu và kiểm tra cả API lấy lần phân tích cũ. Lưu dữ liệu làm việc ở ngoài thư mục ví dụ.
