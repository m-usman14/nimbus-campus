from app import create_app
from app.extensions import db
from config import TestingConfig


def test_home_page():
    app = create_app(TestingConfig)
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Nimbus Campus" in response.data


def test_health_endpoint():
    app = create_app(TestingConfig)
    client = app.test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_favicon_endpoint():
    app = create_app(TestingConfig)
    client = app.test_client()

    response = client.get("/favicon.ico")

    assert response.status_code == 200
    assert response.mimetype == "image/svg+xml"


def test_role_dashboard_routes_require_login():
    app = create_app(TestingConfig)
    client = app.test_client()

    for path in ("/student/dashboard", "/teacher/dashboard", "/admin/dashboard"):
        response = client.get(path)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]


def test_student_registration_login_and_logout():
    app = create_app(TestingConfig)
    client = app.test_client()

    response = client.post("/register", data={
        "full_name": "Test Student",
        "email": "student@example.com",
        "password": "StrongPass123",
        "role": "student",
    }, follow_redirects=False)

    assert response.status_code == 302
    assert "/dashboard" in response.headers["Location"]

    client.post("/logout")
    response = client.post("/login", data={
        "email": "student@example.com",
        "password": "StrongPass123",
    }, follow_redirects=False)

    assert response.status_code == 302
    assert "/dashboard" in response.headers["Location"]


def test_public_registration_cannot_create_admin():
    app = create_app(TestingConfig)
    client = app.test_client()

    response = client.post("/register", data={
        "full_name": "Fake Admin",
        "email": "fakeadmin@example.com",
        "password": "StrongPass123",
        "role": "admin",
    })

    assert response.status_code == 200

    with app.app_context():
        from app.models import User
        assert db.session.execute(db.select(User).where(User.email == "fakeadmin@example.com")).scalar_one_or_none() is None


def test_student_cannot_open_admin_dashboard():
    app = create_app(TestingConfig)
    client = app.test_client()

    client.post("/register", data={
        "full_name": "Test Student",
        "email": "student2@example.com",
        "password": "StrongPass123",
        "role": "student",
    })

    response = client.get("/admin/dashboard")

    assert response.status_code == 403


def test_booking_rejects_invalid_times():
    app = create_app(TestingConfig)
    client = app.test_client()

    client.post("/register", data={
        "full_name": "Booking Student",
        "email": "booking@example.com",
        "password": "StrongPass123",
        "role": "student",
    })

    with app.app_context():
        from app.models import Resource
        resource = Resource(name="Lab 1", category="Laboratory", description="Test lab", location="Test wing", capacity=20)
        db.session.add(resource)
        db.session.commit()
        resource_id = resource.id

    response = client.post(f"/resources/{resource_id}", data={
        "booking_date": "2099-12-10",
        "start_time": "12:00",
        "end_time": "11:00",
        "purpose": "Project work",
    })

    assert response.status_code == 200
    assert b"End time must be after start time" in response.data


def test_pending_booking_conflict_is_blocked():
    app = create_app(TestingConfig)
    client = app.test_client()

    client.post("/register", data={
        "full_name": "Booking Student",
        "email": "conflict@example.com",
        "password": "StrongPass123",
        "role": "student",
    })

    with app.app_context():
        from app.models import Booking, Resource, User
        resource = Resource(name="Lab 2", category="Laboratory", description="Test lab", location="Test wing", capacity=20)
        db.session.add(resource)
        db.session.flush()
        user = db.session.execute(db.select(User).where(User.email == "conflict@example.com")).scalar_one()

        from datetime import date, time
        booking = Booking(
            user_id=user.id,
            resource_id=resource.id,
            booking_date=date(2099, 12, 10),
            start_time=time(9, 0),
            end_time=time(11, 0),
            purpose="Existing reservation",
            status="Pending",
        )
        db.session.add(booking)
        db.session.commit()
        resource_id = resource.id

    response = client.post(f"/resources/{resource_id}", data={
        "booking_date": "2099-12-10",
        "start_time": "10:00",
        "end_time": "12:00",
        "purpose": "Overlapping reservation",
    })

    assert response.status_code == 200
    assert b"overlaps another pending or approved booking" in response.data


def test_adjacent_booking_slots_are_allowed():
    app = create_app(TestingConfig)
    client = app.test_client()

    client.post("/register", data={
        "full_name": "Adjacent Student",
        "email": "adjacent@example.com",
        "password": "StrongPass123",
        "role": "student",
    })

    with app.app_context():
        from app.models import Booking, Resource, User
        from datetime import date, time
        resource = Resource(name="Lab Adjacent", category="Laboratory", description="Test lab", location="Test wing", capacity=20)
        db.session.add(resource)
        db.session.flush()
        user = db.session.execute(db.select(User).where(User.email == "adjacent@example.com")).scalar_one()
        db.session.add(Booking(
            user_id=user.id,
            resource_id=resource.id,
            booking_date=date(2099, 12, 10),
            start_time=time(9, 0),
            end_time=time(11, 0),
            purpose="Existing reservation",
            status="Approved",
        ))
        db.session.commit()
        resource_id = resource.id

    response = client.post(f"/resources/{resource_id}", data={
        "booking_date": "2099-12-10",
        "start_time": "11:00",
        "end_time": "12:00",
        "purpose": "Adjacent reservation",
    }, follow_redirects=False)

    assert response.status_code == 302


def test_cancelled_and_rejected_bookings_do_not_block():
    app = create_app(TestingConfig)
    client = app.test_client()

    client.post("/register", data={
        "full_name": "Status Student",
        "email": "statuses@example.com",
        "password": "StrongPass123",
        "role": "student",
    })

    with app.app_context():
        from app.models import Booking, Resource, User
        from datetime import date, time
        resource = Resource(name="Lab Status", category="Laboratory", description="Test lab", location="Test wing", capacity=20)
        db.session.add(resource)
        db.session.flush()
        user = db.session.execute(db.select(User).where(User.email == "statuses@example.com")).scalar_one()
        db.session.add_all([
            Booking(user_id=user.id, resource_id=resource.id, booking_date=date(2099, 12, 10), start_time=time(9, 0), end_time=time(11, 0), purpose="Cancelled", status="Cancelled"),
            Booking(user_id=user.id, resource_id=resource.id, booking_date=date(2099, 12, 10), start_time=time(9, 30), end_time=time(10, 30), purpose="Rejected", status="Rejected"),
        ])
        db.session.commit()
        resource_id = resource.id

    response = client.post(f"/resources/{resource_id}", data={
        "booking_date": "2099-12-10",
        "start_time": "09:30",
        "end_time": "10:30",
        "purpose": "New reservation",
    }, follow_redirects=False)

    assert response.status_code == 302


def test_admin_can_reject_pending_booking():
    app = create_app(TestingConfig)
    client = app.test_client()

    with app.app_context():
        from app.models import Booking, Resource, User
        from datetime import date, time
        student = User(full_name="Reject Student", email="reject-student@example.com", role="student")
        student.set_password("StrongPass123")
        admin = User(full_name="Reject Admin", email="reject-admin@example.com", role="admin")
        admin.set_password("StrongPass123")
        resource = Resource(name="Lab Reject", category="Laboratory", description="Test lab", location="Test wing", capacity=20)
        db.session.add_all([student, admin, resource])
        db.session.flush()
        booking = Booking(user_id=student.id, resource_id=resource.id, booking_date=date(2099, 12, 10), start_time=time(9, 0), end_time=time(10, 0), purpose="Reject test", status="Pending")
        db.session.add(booking)
        db.session.commit()
        booking_id = booking.id

    client.post("/login", data={"email": "reject-admin@example.com", "password": "StrongPass123"})
    response = client.post(f"/admin/bookings/{booking_id}/reject")

    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(Booking, booking_id).status == "Rejected"


def test_admin_can_approve_pending_booking():
    app = create_app(TestingConfig)
    client = app.test_client()

    with app.app_context():
        from app.models import Booking, Resource, User
        from datetime import date, time

        student = User(full_name="Student", email="student3@example.com", role="student")
        student.set_password("StrongPass123")
        admin = User(full_name="Admin", email="admin@example.com", role="admin")
        admin.set_password("StrongPass123")
        resource = Resource(name="Lab 3", category="Laboratory", description="Test lab", location="Test wing", capacity=20)
        db.session.add_all([student, admin, resource])
        db.session.flush()
        booking = Booking(
            user_id=student.id,
            resource_id=resource.id,
            booking_date=date(2099, 12, 10),
            start_time=time(9, 0),
            end_time=time(10, 0),
            purpose="Admin test",
            status="Pending",
        )
        db.session.add(booking)
        db.session.commit()
        booking_id = booking.id

    client.post("/login", data={"email": "admin@example.com", "password": "StrongPass123"})
    response = client.post(f"/admin/bookings/{booking_id}/approve")

    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(Booking, booking_id).status == "Approved"


def test_admin_can_create_resource():
    app = create_app(TestingConfig)
    client = app.test_client()

    with app.app_context():
        from app.models import User
        admin = User(full_name="Resource Admin", email="resource-admin@example.com", role="admin")
        admin.set_password("StrongPass123")
        db.session.add(admin)
        db.session.commit()

    client.post("/login", data={"email": "resource-admin@example.com", "password": "StrongPass123"})
    response = client.post("/admin/resources", data={
        "name": "Innovation Studio",
        "category": "Meeting Room",
        "description": "Collaborative workspace",
        "location": "Campus Hub",
        "capacity": "12",
    })

    assert response.status_code == 302
    with app.app_context():
        from app.models import Resource
        assert db.session.execute(db.select(Resource).where(Resource.name == "Innovation Studio")).scalar_one_or_none() is not None


def test_disabled_user_session_is_logged_out_by_user_loader():
    app = create_app(TestingConfig)
    client = app.test_client()

    with app.app_context():
        from app.models import User
        student = User(full_name="Disabled Session", email="disabled-session@example.com", role="student")
        student.set_password("StrongPass123")
        db.session.add(student)
        db.session.commit()
        student_id = student.id

    client.post("/login", data={"email": "disabled-session@example.com", "password": "StrongPass123"})
    assert client.get("/dashboard").status_code == 302

    with app.app_context():
        db.session.get(User, student_id).is_active = False
        db.session.commit()

    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_admin_cannot_approve_archived_resource_booking():
    app = create_app(TestingConfig)
    client = app.test_client()

    with app.app_context():
        from app.models import Booking, Resource, User
        from datetime import date, time
        student = User(full_name="Archived Student", email="archived-student@example.com", role="student")
        student.set_password("StrongPass123")
        admin = User(full_name="Archived Admin", email="archived-admin@example.com", role="admin")
        admin.set_password("StrongPass123")
        resource = Resource(name="Archived Lab", category="Laboratory", description="Archived", location="Old wing", capacity=10, is_available=False)
        db.session.add_all([student, admin, resource])
        db.session.flush()
        booking = Booking(user_id=student.id, resource_id=resource.id, booking_date=date(2099, 12, 10), start_time=time(9, 0), end_time=time(10, 0), purpose="Archived test", status="Pending")
        db.session.add(booking)
        db.session.commit()
        booking_id = booking.id

    client.post("/login", data={"email": "archived-admin@example.com", "password": "StrongPass123"})
    response = client.post(f"/admin/bookings/{booking_id}/approve")

    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(Booking, booking_id).status == "Pending"


def test_admin_can_restore_archived_resource():
    app = create_app(TestingConfig)
    client = app.test_client()

    with app.app_context():
        from app.models import Resource, User
        admin = User(full_name="Restore Admin", email="restore-admin@example.com", role="admin")
        admin.set_password("StrongPass123")
        resource = Resource(name="Restorable Lab", category="Laboratory", description="Restore test", location="Campus", capacity=10, is_available=False)
        db.session.add_all([admin, resource])
        db.session.commit()
        resource_id = resource.id

    client.post("/login", data={"email": "restore-admin@example.com", "password": "StrongPass123"})
    response = client.post(f"/admin/resources/{resource_id}/restore")

    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(Resource, resource_id).is_available is True


def test_admin_can_disable_student_account():
    app = create_app(TestingConfig)
    client = app.test_client()

    with app.app_context():
        from app.models import User
        admin = User(full_name="User Admin", email="user-admin@example.com", role="admin")
        admin.set_password("StrongPass123")
        student = User(full_name="Disabled Student", email="disabled@example.com", role="student")
        student.set_password("StrongPass123")
        db.session.add_all([admin, student])
        db.session.commit()
        student_id = student.id

    client.post("/login", data={"email": "user-admin@example.com", "password": "StrongPass123"})
    response = client.post("/admin/users", data={"user_id": student_id, "action": "disable"})

    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(User, student_id).is_active is False
