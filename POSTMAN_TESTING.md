# 📋 Postman Testing - Semua Endpoint

Gunakan **Base URL**:  
```
http://127.0.0.1:8000
```

---

## 1. CREATE USERS (POST)

### 1.1 Create Admin User
```
POST /users/
```
**Headers:**
```
Content-Type: application/json
```
**Body:**
```json
{
  "username": "adminuser",
  "email": "admin@example.com",
  "password": "Admin123!",
  "role": "admin"
}
```

### 1.2 Create Staff User
```
POST /users/
```
**Headers:**
```
Content-Type: application/json
```
**Body:**
```json
{
  "username": "staffuser",
  "email": "staff@example.com",
  "password": "Staff123!",
  "role": "staff"
}
```

### 1.3 Test Validasi Error - Username Invalid
```json
{
  "username": "user",
  "email": "test@example.com",
  "password": "Password123!",
  "role": "staff"
}
```

### 1.4 Test Validasi Error - Password Invalid
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "weak",
  "role": "staff"
}
```

---

## 2. READ OPERATIONS (GET)

### 2.1 Get All Users - Admin
```
GET /users/
```
**Headers:**
```
X-User-ID: 1
X-Username: adminuser
X-User-Role: admin
```

### 2.2 Get All Users - Staff (403 Forbidden)
```
GET /users/
```
**Headers:**
```
X-User-ID: 2
X-Username: staffuser
X-User-Role: staff
```

### 2.3 Get Specific User - Admin
```
GET /users/2
```
**Headers:**
```
X-User-ID: 1
X-Username: adminuser
X-User-Role: admin
```

### 2.4 Get Specific User - Staff (Own Data)
```
GET /users/2
```
**Headers:**
```
X-User-ID: 2
X-Username: staffuser
X-User-Role: staff
```

### 2.5 Get Specific User - Staff Other User (403)
```
GET /users/1
```
**Headers:**
```
X-User-ID: 2
X-Username: staffuser
X-User-Role: staff
```

### 2.6 Get Non-Existent User
```
GET /users/999
```
**Headers:**
```
X-User-ID: 1
X-Username: adminuser
X-User-Role: admin
```

---

## 3. UPDATE OPERATIONS (PUT)

### 3.1 Update User - Admin
```
PUT /users/2
```
**Headers:**
```
Content-Type: application/json
X-User-ID: 1
X-Username: adminuser
X-User-Role: admin
```
**Body:**
```json
{
  "username": "updatedstaff",
  "email": "updated@example.com"
}
```

### 3.2 Update User - Staff (403 Forbidden)
```
PUT /users/1
```
**Headers:**
```
Content-Type: application/json
X-User-ID: 2
X-Username: staffuser
X-User-Role: staff
```
**Body:**
```json
{
  "username": "trytochange"
}
```

### 3.3 Update User dengan Validasi Password
```
PUT /users/2
```
**Headers:**
```
Content-Type: application/json
X-User-ID: 1
X-Username: adminuser
X-User-Role: admin
```
**Body:**
```json
{
  "password": "NewPass123!"
}
```

---

## 4. DELETE OPERATIONS (DELETE)

### 4.1 Delete User - Admin
```
DELETE /users/2
```
**Headers:**
```
X-User-ID: 1
X-Username: adminuser
X-User-Role: admin
```

### 4.2 Delete User - Staff (403 Forbidden)
```
DELETE /users/1
```
**Headers:**
```
X-User-ID: 2
X-Username: staffuser
X-User-Role: staff
```

### 4.3 Delete Non-Existent User
```
DELETE /users/999
```
**Headers:**
```
X-User-ID: 1
X-Username: adminuser
X-User-Role: admin
```

---

## 5. TEST AUTHENTICATION ERRORS

### 5.1 Missing Headers
```
GET /users/
```
_No headers → Expected 401 Unauthorized_

### 5.2 Invalid Role
```
GET /users/
```
**Headers:**
```
X-User-ID: 1
X-Username: adminuser
X-User-Role: invalidrole
```

### 5.3 User Not Found
```
GET /users/
```
**Headers:**
```
X-User-ID: 999
X-Username: unknown
X-User-Role: admin
```

---

## 🎯 Expected Results

-  **200 OK** – Success  
-  **201 Created** – User created successfully  
-  **400 Bad Request** – Validation errors  
-  **403 Forbidden** – No permission  
-  **404 Not Found** – User not found  
-  **422 Unprocessable Entity** – Data validation failed  

