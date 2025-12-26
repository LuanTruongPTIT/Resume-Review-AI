# Resume Review App

Ứng dụng đánh giá CV được xây dựng với FastAPI.

> 📚 **System Design Documentation**: Detailed architecture and technology stack are described in [SYSTEM_DESIGN.md](./SYSTEM_DESIGN.md).

## Cài đặt

1. Di chuyển vào thư mục app:

```bash
cd apps/backend/app
```

2. Kích hoạt môi trường ảo:

```bash
source .venv/bin/activate
```

3. Cài đặt các thư viện cần thiết (nếu chưa cài):

```bash
pip install -r requirements.txt
```

4. Chạy ứng dụng:

```bash
python main.py
```

Hoặc sử dụng uvicorn trực tiếp:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Tắt môi trường ảo

Khi hoàn thành công việc, bạn có thể tắt môi trường ảo:

```bash
deactivate
```

## API Endpoints

- `GET /` - Trang chủ API
- `GET /health` - Kiểm tra trạng thái API

## Cấu trúc dự án

```
resume-review-app/
├── apps/
│   └── backend/
│       └── app/
│           ├── .venv/          # Môi trường ảo
│           ├── __init__.py
│           ├── main.py
│           └── requirements.txt
├── requirements.txt            # Requirements gốc (có thể xóa)
└── README.md
```
