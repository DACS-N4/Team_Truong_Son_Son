# CareerLens cho nhóm ba người

**Bài thử đầu tiên** — Chọn CV01 và Backend Developer Java, xem vì sao Java đủ cho nhóm “Java hoặc Kotlin”, rồi kiểm tra Docker đang ở trạng thái “Chưa rõ”. Đổi sang CV02 để thấy Spring Boot là “Chưa đáp ứng”.

Bản khởi động này chạy trên máy cá nhân bằng dữ liệu giả lập. Mở [Quy ước nhóm](docs/QUY_UOC.md) trước khi chia việc. Xem [Đặc tả JSON](docs/DU_LIEU.md) khi viết code.

## 1. Chạy trên Windows

Cài Python 3.12 và Node.js 24 kèm npm. Giải nén ZIP, mở đúng thư mục có `start.py` bằng VS Code. Chọn Terminal → New Terminal. Cần Internet để tải các gói phụ thuộc.

```powershell
py -3.12 --version
node --version
py -3.12 start.py
```

Nếu máy dùng lệnh `python` thay cho `py`, kiểm tra `python --version` rồi chạy `python start.py`. Trên macOS hoặc Linux dùng `python3.12 start.py`. Lệnh tạo môi trường .venv, cài các gói, dựng giao diện, chạy kiểm thử khi dùng bộ nhớ và mở máy chủ cục bộ. Khi thấy Uvicorn đang chạy, truy cập [trang đối chiếu](http://127.0.0.1:8000) hoặc [Swagger](http://127.0.0.1:8000/docs). Nhấn Ctrl+C để dừng. Thêm `--check` nếu chỉ muốn kiểm tra cài đặt.

Mặc định ứng dụng đọc tệp mẫu khi khởi động và giữ kết quả trong bộ nhớ. Khởi động lại sẽ xóa kết quả tạm. Nếu đã cài xong và không đổi thư viện hay giao diện, chạy nhanh bằng lệnh bên dưới ở thư mục gốc.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --port 8000
```

## 2. Ba người cùng sửa code

Sau khi chạy lần đầu, dừng máy chủ cũ. Dùng hai cửa sổ PowerShell tại thư mục gốc.

**Cửa sổ API**

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

**Cửa sổ giao diện**

```powershell
cd frontend
npm.cmd run dev
```

Mở [giao diện phát triển](http://127.0.0.1:5173). Vite chuyển yêu cầu /api sang cổng 8000. Sửa tệp JSON xong, khởi động lại API để đọc dữ liệu mới. Khi chạy trên cổng 8000, giao diện là bản đã build gần nhất.

## 3. Lưu lịch sử thử bằng PostgreSQL

Mỗi thành viên dùng cơ sở dữ liệu cục bộ riêng, cùng phiên bản bảng. Có thể dùng PostgreSQL 16 đã cài hoặc Docker Compose. Dành riêng một database cho demo, vì ứng dụng tự tạo schema `careerlens_demo`, nạp dữ liệu giả và lưu kết quả mỗi khi đối chiếu. Không kết nối vào database đang dùng thật.

Nếu đã có Docker Compose, mở PowerShell ở thư mục gốc sau bước 1. Nhập mật khẩu cục bộ do bạn đặt, dùng chữ và số để tránh ký tự cần mã hóa trong URL. Giữ lại mật khẩu này để kết nối lần sau với cùng volume.

```powershell
$env:CL_PASSWORD = Read-Host "Mat khau cho database demo"
docker compose up -d --wait db
$env:CAREERLENS_DEMO_DB = "postgresql://careerlens:$($env:CL_PASSWORD)@127.0.0.1:55432/careerlens_demo"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --port 8000
```

Với PostgreSQL cài riêng, đặt biến `CAREERLENS_DEMO_DB` bằng URL của database demo đã tạo. Tài khoản cần quyền tạo schema. Không chép mật khẩu vào Git. Nếu không đặt biến, ứng dụng chạy trong bộ nhớ. Biến môi trường cần được đặt trong cùng cửa sổ chạy API.

**Tự kiểm tra** — Xem dữ liệu JSON ở cuối bảng, lưu `analysis_id`, dừng và chạy lại API với cùng database. Tại Swagger, dùng GET /api/v1/analyses/{analysis_id} để mở kết quả cũ. Dừng Docker bằng `docker compose stop db`. Muốn trở lại bộ nhớ, chạy `Remove-Item Env:CAREERLENS_DEMO_DB` rồi khởi động lại API. Khi đổi nội dung mẫu, tạo mã phiên bản mới để không ghi đè phiên bản cũ.

## 4. Kiểm tra trước khi ghép nhánh

Chạy ở thư mục gốc, dùng chế độ bộ nhớ để tránh ghi kết quả thử vào database.

```powershell
cd backend
..\.venv\Scripts\python.exe -m unittest discover -s tests -v
cd ..
cd frontend
npm.cmd run build
```

Nếu đổi cấu trúc dữ liệu đã được nhóm đồng ý, sửa model Python rồi chạy từ thư mục gốc theo thứ tự sau. Kiểm tra thay đổi trong Git trước khi commit vì lệnh đầu cập nhật cả kết quả mẫu.

```powershell
.\.venv\Scripts\python.exe backend/export_contracts.py
cd frontend
npm.cmd run generate
npm.cmd run build
cd ..
```

## 5. Giới hạn bản khởi động

Ứng dụng có sẵn đối chiếu theo quy tắc, 2 CV × 5 JD giả lập, API, lưu kết quả tùy chọn và kiểm thử. Mỗi lần mở trang sẽ tạo một phân tích mẫu. Tất cả dữ liệu đầu vào đều đọc từ JSON. Trong chế độ PostgreSQL, máy chủ lưu thêm bản chụp của CV, JD và kết quả. Các bảng JSONB này phục vụ thử tích hợp.

Đăng nhập, phân quyền, tải CV, đọc PDF, nhập kho tin, xếp hạng, lập lịch học và LLM thuộc các tuần sau. Bản này chưa phân quyền, chỉ dùng dữ liệu giả trên máy cá nhân. Không đưa lên Internet hay nhập CV thật. Phông Public Sans kèm giấy phép OFL trong frontend/public.
