# FastAPI-based TOPTEN BALI TOUR APP
FastAPI untuk TOPTEN BALI TOUR ini menggunakan Python versi 3.14.0, yang menyediakan struktur endpoint CRUD untuk manajemen data paket (tour, activity, dan rental kendaraan), dan booking paket.

Project ini menggunakan:
- SQLAlchemy ORM untuk modeling database
- Pydantic untuk validasi request/respone
- FastAPI Routers untuk struktur API
- Hypercorn (HTTP 2) dan Uvicorn (HTTP 1.1) untuk testing performa
- Locust untuk mengukur dan membandingkan kinerja HTTP 1.1 dan HTTP 2

## Intalasi 
- `git clone https://github.com/Benedictaurie/topten_fastapi.git`
- `pip install -r requirements.txt`