import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session
from sqlmodel.pool import StaticPool

from app.main import app
from app.database import get_session
from app.models import User

# Setup test database
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",  # In-memory SQLite untuk testing
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()

class TestUserCreate:
    def test_create_user_success(self, client: TestClient):
        """Test create user berhasil"""
        response = client.post("/users/", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "Password123!",
            "role": "staff"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
        assert data["role"] == "staff"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_user_invalid_username(self, client: TestClient):
        """Test create user dengan username invalid"""
        response = client.post("/users/", json={
            "username": "TEST",  # terlalu pendek
            "email": "test2@example.com",
            "password": "Password123!",
            "role": "staff"
        })
        assert response.status_code == 422

    def test_create_user_invalid_password(self, client: TestClient):
        """Test create user dengan password invalid"""
        response = client.post("/users/", json={
            "username": "testuser2",
            "email": "test2@example.com",
            "password": "weak",  # tidak memenuhi requirements
            "role": "staff"
        })
        assert response.status_code == 422

    def test_create_user_duplicate_username(self, client: TestClient, session: Session):
        """Test create user dengan username yang sudah ada"""
        # Create first user langsung ke database
        user = User(
            username="uniqueuser",
            email="unique@example.com",
            password="Password123!",
            role="staff"
        )
        session.add(user)
        session.commit()
        
        # Try to create user with same username
        response = client.post("/users/", json={
            "username": "uniqueuser",  # duplicate
            "email": "another@example.com",
            "password": "Password123!",
            "role": "staff"
        })
        assert response.status_code == 400

class TestUserRead:
    def test_get_all_users_as_admin(self, client: TestClient, session: Session):
        """Test get all users sebagai admin"""
        # Setup data langsung ke database
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        staff_user = User(
            username="staffuser", 
            email="staff@example.com",
            password="Staff123!",
            role="staff"
        )
        session.add(admin_user)
        session.add(staff_user)
        session.commit()
        
        response = client.get("/users/", headers={
            "X-User-ID": str(admin_user.id),
            "X-Username": "adminuser",
            "X-User-Role": "admin"
        })
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_all_users_as_staff(self, client: TestClient, session: Session):
        """Test get all users sebagai staff (harusnya forbidden)"""
        staff_user = User(
            username="staffuser",
            email="staff@example.com", 
            password="Staff123!",
            role="staff"
        )
        session.add(staff_user)
        session.commit()
        
        response = client.get("/users/", headers={
            "X-User-ID": str(staff_user.id),
            "X-Username": "staffuser",
            "X-User-Role": "staff"
        })
        assert response.status_code == 403

    def test_get_user_by_id_as_owner(self, client: TestClient, session: Session):
        """Test get user oleh pemilik data (staff)"""
        staff_user = User(
            username="staffuser",
            email="staff@example.com",
            password="Staff123!",
            role="staff"
        )
        session.add(staff_user)
        session.commit()
        
        response = client.get(f"/users/{staff_user.id}", headers={
            "X-User-ID": str(staff_user.id),
            "X-Username": "staffuser",
            "X-User-Role": "staff"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "staffuser"

    def test_get_user_by_id_as_non_owner(self, client: TestClient, session: Session):
        """Test get user oleh staff yang bukan pemilik data"""
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        staff_user = User(
            username="staffuser",
            email="staff@example.com",
            password="Staff123!",
            role="staff"
        )
        session.add(admin_user)
        session.add(staff_user)
        session.commit()
        
        response = client.get(f"/users/{admin_user.id}", headers={
            "X-User-ID": str(staff_user.id),
            "X-Username": "staffuser",
            "X-User-Role": "staff"
        })
        assert response.status_code == 403

    def test_get_nonexistent_user(self, client: TestClient, session: Session):
        """Test get user yang tidak ada"""
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        session.add(admin_user)
        session.commit()
        
        response = client.get("/users/999", headers={
            "X-User-ID": str(admin_user.id),
            "X-Username": "adminuser",
            "X-User-Role": "admin"
        })
        assert response.status_code == 404

class TestUserUpdate:
    def test_update_user_as_admin(self, client: TestClient, session: Session):
        """Test update user sebagai admin"""
        user_to_update = User(
            username="originaluser",
            email="original@example.com",
            password="Password123!",
            role="staff"
        )
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        session.add(user_to_update)
        session.add(admin_user)
        session.commit()
        
        response = client.put(f"/users/{user_to_update.id}", json={
            "username": "updateduser",
            "email": "updated@example.com"
        }, headers={
            "X-User-ID": str(admin_user.id),
            "X-Username": "adminuser",
            "X-User-Role": "admin"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "updateduser"
        assert data["email"] == "updated@example.com"

    def test_update_user_as_staff(self, client: TestClient, session: Session):
        """Test update user sebagai staff (harusnya forbidden)"""
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        staff_user = User(
            username="staffuser",
            email="staff@example.com",
            password="Staff123!",
            role="staff"
        )
        session.add(admin_user)
        session.add(staff_user)
        session.commit()
        
        response = client.put(f"/users/{admin_user.id}", json={
            "username": "updateduser"
        }, headers={
            "X-User-ID": str(staff_user.id),
            "X-Username": "staffuser",
            "X-User-Role": "staff"
        })
        assert response.status_code == 403

class TestUserDelete:
    def test_delete_user_as_admin(self, client: TestClient, session: Session):
        """Test delete user sebagai admin"""
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        user_to_delete = User(
            username="tobedeleted",
            email="delete@example.com",
            password="Password123!",
            role="staff"
        )
        session.add(admin_user)
        session.add(user_to_delete)
        session.commit()
        
        user_id = user_to_delete.id
        
        response = client.delete(f"/users/{user_id}", headers={
            "X-User-ID": str(admin_user.id),
            "X-Username": "adminuser",
            "X-User-Role": "admin"
        })
        assert response.status_code == 200
        
        # Verify user is actually deleted
        deleted_user = session.get(User, user_id)
        assert deleted_user is None

    def test_delete_user_as_staff(self, client: TestClient, session: Session):
        """Test delete user sebagai staff (harusnya forbidden)"""
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        staff_user = User(
            username="staffuser",
            email="staff@example.com",
            password="Staff123!",
            role="staff"
        )
        session.add(admin_user)
        session.add(staff_user)
        session.commit()
        
        response = client.delete(f"/users/{admin_user.id}", headers={
            "X-User-ID": str(staff_user.id),
            "X-Username": "staffuser",
            "X-User-Role": "staff"
        })
        assert response.status_code == 403

    def test_delete_nonexistent_user(self, client: TestClient, session: Session):
        """Test delete user yang tidak ada"""
        admin_user = User(
            username="adminuser",
            email="admin@example.com",
            password="Admin123!",
            role="admin"
        )
        session.add(admin_user)
        session.commit()
        
        response = client.delete("/users/999", headers={
            "X-User-ID": str(admin_user.id),
            "X-Username": "adminuser",
            "X-User-Role": "admin"
        })
        assert response.status_code == 404