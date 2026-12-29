# CareerLens — Quy ước tích hợp cho nhóm 3 người

Bản đề xuất 1.0 cho tuần 1–3. Mục tiêu cuối tuần 3 là chọn một hồ sơ, chọn một tin, đối chiếu ngay trên website và mở lại được bằng mã phân tích trong lúc ứng dụng đang chạy.

## 1. Chọn công nghệ

| Thành phần | Đề xuất | Lý do |
|---|---|---|
| Giao diện | React 19, TypeScript, Vite, Node.js 24 | Dùng chung một giao diện. TypeScript lấy kiểu dữ liệu từ đặc tả API để phát hiện thay đổi khi biên dịch. |
| API | Python 3.12, FastAPI, Pydantic | Kiểm tra đầu vào và xuất OpenAPI. Tận dụng Python cho xử lý văn bản và thuật toán. |
| Dữ liệu | PostgreSQL 16 và psycopg | Khóa ngoại liên kết lần phân tích với đúng phiên bản hồ sơ và tin. JSONB lưu bản chụp phục vụ thử nghiệm. |
| Kiểm thử | unittest, FastAPI TestClient, JSON Schema | Chạy cùng các ca trên máy cá nhân và khi gửi thay đổi lên GitHub. |
| Quản lý mã | Một kho GitHub riêng tư, một nhánh chính và nhánh ngắn cho từng việc | Ba người có thể xem toàn bộ thay đổi liên quan trong một lần duyệt. |

Bắt đầu bằng một ứng dụng có các module riêng. Trên máy mỗi người, chạy API và giao diện từ cùng kho mã. Dùng chung cấu trúc bảng, dữ liệu giả và quy tắc. Khi cần lịch sử bền vững, dùng PostgreSQL riêng trên từng máy. Bản tích hợp của nhóm truy cập một database thử riêng qua API. Trình duyệt chỉ gọi FastAPI.

## 2. Ai làm ở đâu?

| Người | Thư mục trong frontend/src/features | Thư mục trong backend/app | Giao cho nhóm |
|---|---|---|---|
| TV1 | cv, sau đó thêm auth và profile | cv, sau đó thêm auth và profile | CV theo phiên bản, kỹ năng, bằng chứng, số tháng và quyền truy cập |
| TV2 | jobs, sau đó thêm market | jobs, sau đó thêm market | JD theo phiên bản, yêu cầu đã tách, câu gốc, loại yêu cầu và từ điển kỹ năng |
| TV3 | matching, roadmap | matching, roadmap | Kết quả từng yêu cầu, lý do, mã lần phân tích, lịch học và tiến độ |

**Thư mục dùng chung**

- `contracts/skills.json` là danh mục kỹ năng gốc. TV2 duy trì, TV1 và TV3 kiểm tra ảnh hưởng của thay đổi.
- `contracts/examples/cv` do TV1 quản lý. `contracts/examples/jd` do TV2 quản lý. TV3 kiểm tra kết quả đối chiếu. Các ví dụ đều giả lập, khác với tin tuyển dụng khảo sát tuần 1.
- `backend/app/main.py` kết nối các API. `frontend/src/main.tsx` ghép màn hình. Đề xuất TV1 điều phối việc sửa hai tệp này trong đợt đầu. Khi thêm màn hình, người phụ trách gửi thay đổi để một bạn khác duyệt.
- `backend/app/shared`, `frontend/src/shared` và `database` chứa phần dùng chung. Ghi người đang sửa trong công việc trên GitHub. Đề xuất thêm tệp SQL đánh số tiếp theo khi thay đổi cơ sở dữ liệu.
- `contracts/schemas`, `contracts/openapi.json` và `frontend/src/shared/api.d.ts` được sinh từ model Python. Đổi model rồi sinh lại bằng lệnh trong README.

## 3. Cách giao dữ liệu

TV1 và TV2 giữ câu gốc để TV3 giải thích được từng kết luận. Ví dụ sau minh họa một yêu cầu có hai lựa chọn. Bản chạy đầy đủ trong ZIP có thêm các yêu cầu khác.

**TV1 gửi hồ sơ có dẫn chứng**

```json
{
  "schema_version": "1.0",
  "cv_version_id": "cv_demo_v1",
  "label": "Hồ sơ mẫu",
  "experience_months": 6,
  "evidence": [
    {
      "evidence_id": "E01",
      "skill_id": "java",
      "source": "project",
      "quote": "Tôi dùng Java để quản lý sách.",
      "confirmed": true
    }
  ],
  "confirmed_missing": []
}
```

**TV2 gửi yêu cầu của tin**

```json
{
  "schema_version": "1.0",
  "jd_version_id": "jd_demo_v1",
  "title": "Backend Developer",
  "min_experience_months": 12,
  "requirements": [
    {
      "requirement_id": "R01",
      "kind": "required",
      "any_of": ["java", "kotlin"],
      "quote": "Có kinh nghiệm với Java hoặc Kotlin."
    }
  ]
}
```

**TV3 nhận hai mã phiên bản đã có trong hệ thống** qua POST /api/v1/analyses. Trong bộ mẫu chạy sẵn, dùng nội dung sau.

```json
{
  "cv_version_id": "cv01_v1",
  "jd_version_id": "jd01_v1"
}
```

Máy chủ lấy đầu vào theo phiên bản và trả mã lần phân tích, từng dòng yêu cầu, trạng thái, lý do, dẫn chứng, tỷ lệ yêu cầu bắt buộc có bằng chứng và khoảng cách kinh nghiệm. TV1 có thể dùng `analysis_id` để mở lại từ lịch sử. TV2 có thể truyền `jd_version_id` từ trang chi tiết tin.

## 4. Chốt từ điển kỹ năng

Dùng mã chữ thường, không dấu, nối từ bằng gạch dưới. Tên hiển thị và bí danh có thể khác nhau. So sánh bằng mã, không dò chuỗi con. Chỉ chuẩn hóa cụm kỹ năng sau khi đã xác định ranh giới từ trong CV hoặc JD.

| Cụm gốc | Mã thống nhất | Điều cần tránh |
|---|---|---|
| Java | java | Không nhận JavaScript là Java |
| JS, JavaScript | javascript | Không gộp TypeScript |
| Node.js, NodeJS, Node JS | node_js | Không tạo ba mã |
| React, ReactJS, React.js | react | Không gộp React Native |
| SpringBoot, Spring Boot | spring_boot | Không coi mọi dự án Spring đều dùng Spring Boot |
| PostgreSQL, Postgres | postgresql | Không gộp MySQL với PostgreSQL |
| C, C++, C# | c, cpp, csharp | Không xóa các ký tự + và # |

Từ điển ban đầu có 70 mục. Khi xuất hiện cụm mới, tra danh mục trước. Nếu cùng nghĩa, thêm bí danh. Nếu là kỹ năng khác, tạo mã mới, ví dụ đúng và ví dụ dễ nhầm. TV2 tăng phiên bản từ điển, chạy kiểm thử rồi yêu cầu TV1 hoặc TV3 duyệt. Cụm chưa xác định được phải chờ rà soát, không tự quy thành kỹ năng còn thiếu.

## 5. Cách ghép trên GitHub

Một người đưa toàn bộ thư mục dự án sau giải nén lên kho riêng tư và mời hai người còn lại. Mỗi người clone một lần. Với nhóm ba người, đề xuất dùng main và nhánh ngắn theo công việc để giảm số lần ghép. Nếu nhóm đã lập develop thì dùng develop làm nhánh tích hợp ở các bước dưới.

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/tv3-matching
```

TV1 có thể đặt tên nhánh feat/tv1-cv, TV2 dùng feat/tv2-jobs. Trước khi gửi thay đổi, chạy kiểm thử và build theo README. Ví dụ TV3 chỉ đưa vào Git những tệp đã sửa cho chức năng đối chiếu.

```bash
git status
git add backend/app/matching frontend/src/features/matching backend/tests
git diff --cached
git commit -m "feat: explain each matching result"
git push -u origin feat/tv3-matching
```

Mở Pull Request, ghi đầu vào, kết quả mong đợi và kết quả đã thử. Một thành viên khác đọc phần thay đổi trước khi ghép. Với thay đổi JSON, gửi cùng model, ví dụ, kiểm thử, OpenAPI và kiểu TypeScript. Cả ba thống nhất trước khi xóa hoặc đổi nghĩa một trường.

## 6. Ba tuần đầu làm gì?

| Mốc | TV1 | TV2 | TV3 |
|---|---|---|---|
| Buổi đầu | Kiểm tra CV01 và cách ghi dẫn chứng | Kiểm tra JD01 và mã kỹ năng | Thử đối chiếu CV01 với JD01, kiểm tra Java, Docker và kinh nghiệm |
| Cuối tuần 1 | Xác nhận hai hồ sơ giả lập | Rà năm tin dùng để chấm và danh mục kỹ năng | Chấm thử 10 cặp với người thứ hai, ghi bất đồng |
| Cuối tuần 2 | Chốt cấu trúc CV và mã phiên bản | Chốt cấu trúc JD và nhóm lựa chọn | Chốt JSON kết quả, vẽ màn hình đối chiếu và lịch học |
| Cuối tuần 3 | Nhập tay và lưu hồ sơ theo tài khoản | Dán và lưu tin, hiển thị nút đối chiếu | Nối nguồn dữ liệu đã lưu, hiển thị bằng chứng và lưu mã phân tích |

**Ca nghiệm thu chung** — Với CV01 và JD01 của bản demo, cả ba máy phải hiện 3/4 yêu cầu bắt buộc có bằng chứng, Docker chưa rõ và còn thiếu 6 tháng kinh nghiệm. Redis là ưu tiên, Kafka bị loại trừ. Đổi sang CV02 phải thấy Spring Boot chưa đáp ứng. Chỉ khi người dùng xác nhận muốn học mới chuyển kỹ năng sang lịch.

## 7. Giới hạn và quyết định cần xác nhận

Đây là bản tích hợp mẫu. Khi thay dữ liệu giả bằng dữ liệu thật, TV1 cần hoàn thiện đăng nhập và quyền đọc từng phiên bản trước. Chỉ đưa dữ liệu giả vào Git. CV thật cần sự đồng ý sử dụng, ẩn danh và lưu riêng ngoài kho mã.

Thang chấm thủ công 0–2 phục vụ đánh giá cả cặp. Tỷ lệ hiện trên giao diện chỉ đếm số yêu cầu bắt buộc có bằng chứng. Chưa dùng trọng số để suy ra điểm tổng hoặc xác suất trúng tuyển. Bộ 10 cặp thử dùng để kiểm tra luồng và quy tắc, chưa đủ để kết luận mô hình xếp hạng tốt.
