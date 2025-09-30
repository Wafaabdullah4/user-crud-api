# User CRUD API

API untuk manajemen users dengan **FastAPI**, dilengkapi validasi data, sistem otorisasi berbasis role, dan **database SQLite**.  

## 📋 Fitur
- ✨ CRUD Operations untuk Users (Create, Read, Update, Delete)  
- ✅ Validasi data ketat (username, email, password)  
- 🔐 Sistem otorisasi berdasarkan role (`admin` / `staff`)  
- 🗄️ **Database SQLite** dengan SQLModel
- 🧪 Unit tests lengkap (**14 tests – 100% passed**)  
- 🚫 Tanpa JWT (menggunakan header-based authentication)  

---

## 🚀 Cara Menjalankan  

### 🔑 Prerequisites
- Python **3.8+**  
- Pip (Python package manager)  

---

### 📥 Step 1: Setup Project  

1. **Download & extract** file `user-crud-api.zip`  
2. **Buka terminal / command prompt**  
3. **Masuk ke folder project**:
   ```bash
   cd path_ke_folder_user-crud-api
   ```

### 🐍 Step 2: Setup Virtual Environment

**Buat virtual environment**
```bash
python -m venv venv
```

**Aktifkan virtual environment**
```bash
# Windows
venv\Scripts\activate  

# Mac/Linux
source venv/bin/activate
```

**Install dependencies**
```bash
pip install -r requirements.txt
```

---

### ▶️ Step 3: Jalankan Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Output yang diharapkan:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

💾 Database akan otomatis dibuat di file **users.db**

---

## 🔗 Akses Aplikasi
- Swagger UI → http://127.0.0.1:8000/docs  
- Redoc → http://127.0.0.1:8000/redoc  
- Base URL → `http://127.0.0.1:8000`  

---

## 🧪 Testing

### 1. Jalankan Unit Tests
Buka terminal baru (server tetap jalan), lalu jalankan:
```bash
pytest tests/ -v
```

**Expected Output:**
```
14 passed in X.XXs
```

### 2. Test Manual dengan Postman
(lihat saja di Postman Testing MD)
