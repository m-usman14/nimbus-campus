from functools import wraps

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import true

from app.extensions import db
from app.models import Booking, Resource, User
from app.services.booking_service import (
    BookingValidationError,
    booking_resource_lock,
    has_conflict,
    parse_booking_request,
)


main_bp = Blueprint("main", __name__)


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/health")
def health():
    return jsonify(status="ok", service="Nimbus Campus")


@main_bp.route("/favicon.ico")
def favicon():
    from flask import send_from_directory
    return send_from_directory("static", "favicon.svg", mimetype="image/svg+xml")


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = db.session.execute(db.select(User).where(User.email == email)).scalar_one_or_none()

        if not user or not user.check_password(password) or not user.is_active:
            flash("Invalid email or password.", "danger")
        else:
            login_user(user)
            return redirect(url_for("main.dashboard"))

    return render_template("login.html", page_title="Login")


@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "student")

        if role not in ("student", "teacher"):
            flash("Choose a valid account type.", "danger")
        elif len(full_name) < 2:
            flash("Enter your full name.", "danger")
        elif "@" not in email or "." not in email:
            flash("Enter a valid email address.", "danger")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "danger")
        elif db.session.execute(db.select(User).where(User.email == email)).scalar_one_or_none():
            flash("An account with that email already exists.", "danger")
        else:
            user = User(full_name=full_name, email=email, role=role)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Your account has been created.", "success")
            return redirect(url_for("main.dashboard"))

    return render_template("register.html", page_title="Register")


@main_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "success")
    return redirect(url_for("main.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    dashboards = {
        "student": "main.student_dashboard",
        "teacher": "main.teacher_dashboard",
        "admin": "main.admin_dashboard",
    }
    return redirect(url_for(dashboards[current_user.role]))


@main_bp.route("/student/dashboard")
@role_required("student", "admin")
def student_dashboard():
    from datetime import date

    active_count = db.session.scalar(
        db.select(db.func.count(Booking.id)).where(
            Booking.user_id == current_user.id,
            Booking.status.in_(["Pending", "Approved"]),
            Booking.booking_date >= date.today(),
        )
    )
    pending_count = db.session.scalar(
        db.select(db.func.count(Booking.id)).where(
            Booking.user_id == current_user.id,
            Booking.status == "Pending",
        )
    )
    resource_count = db.session.scalar(db.select(db.func.count(Resource.id)).where(Resource.is_available == true()))
    dashboard_resources = db.session.execute(
        db.select(Resource).where(Resource.is_available == true()).order_by(Resource.name).limit(5)
    ).scalars().all()
    upcoming = db.session.execute(
        db.select(Booking).where(
            Booking.user_id == current_user.id,
            Booking.status.in_(["Pending", "Approved"]),
            Booking.booking_date >= date.today(),
        ).order_by(Booking.booking_date, Booking.start_time).limit(5)
    ).scalars().all()
    return render_template("dashboard.html", role="Student", role_label="Student portal", active_count=active_count, pending_count=pending_count, resource_count=resource_count, dashboard_bookings=upcoming, dashboard_resources=dashboard_resources)


@main_bp.route("/teacher/dashboard")
@role_required("teacher", "admin")
def teacher_dashboard():
    from datetime import date

    active_count = db.session.scalar(
        db.select(db.func.count(Booking.id)).where(
            Booking.user_id == current_user.id,
            Booking.status.in_(["Pending", "Approved"]),
            Booking.booking_date >= date.today(),
        )
    )
    pending_count = db.session.scalar(
        db.select(db.func.count(Booking.id)).where(
            Booking.user_id == current_user.id,
            Booking.status == "Pending",
        )
    )
    resource_count = db.session.scalar(db.select(db.func.count(Resource.id)).where(Resource.is_available == true()))
    dashboard_resources = db.session.execute(
        db.select(Resource).where(Resource.is_available == true()).order_by(Resource.name).limit(5)
    ).scalars().all()
    upcoming = db.session.execute(
        db.select(Booking).where(
            Booking.user_id == current_user.id,
            Booking.status.in_(["Pending", "Approved"]),
            Booking.booking_date >= date.today(),
        ).order_by(Booking.booking_date, Booking.start_time).limit(5)
    ).scalars().all()
    return render_template("dashboard.html", role="Teacher", role_label="Teacher portal", active_count=active_count, pending_count=pending_count, resource_count=resource_count, dashboard_bookings=upcoming, dashboard_resources=dashboard_resources)


@main_bp.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():
    bookings = db.session.execute(
        db.select(Booking).order_by(Booking.created_at.desc())
    ).scalars().all()
    resource_count = db.session.scalar(db.select(db.func.count(Resource.id)))
    user_count = db.session.scalar(db.select(db.func.count(User.id)))
    return render_template(
        "admin_dashboard.html",
        role="Admin",
        role_label="Administration",
        bookings=bookings,
        resource_count=resource_count,
        user_count=user_count,
    )


@main_bp.route("/resources")
@login_required
def resources():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    statement = db.select(Resource).where(Resource.is_available == true())
    if search:
        statement = statement.where(
            db.or_(
                Resource.name.ilike(f"%{search}%"),
                Resource.location.ilike(f"%{search}%"),
            )
        )
    if category:
        statement = statement.where(Resource.category == category)

    resource_items = db.session.execute(statement.order_by(Resource.name)).scalars().all()
    categories = db.session.execute(db.select(Resource.category).distinct()).scalars().all()
    return render_template("resources.html", resources=resource_items, categories=categories)


@main_bp.route("/resources/<int:resource_id>", methods=["GET", "POST"])
@login_required
def resource_detail(resource_id):
    resource = db.session.get(Resource, resource_id)
    if resource is None:
        abort(404)

    if request.method == "POST":
        if current_user.role not in ("student", "teacher"):
            abort(403)

        try:
            with booking_resource_lock(resource.id):
                resource, booking_date, start_time, end_time, purpose = parse_booking_request(
                    resource.id,
                    request.form.get("booking_date", ""),
                    request.form.get("start_time", ""),
                    request.form.get("end_time", ""),
                    request.form.get("purpose", ""),
                )
                booking = Booking(
                    user_id=current_user.id,
                    resource_id=resource.id,
                    booking_date=booking_date,
                    start_time=start_time,
                    end_time=end_time,
                    purpose=purpose,
                    status="Pending",
                )
                db.session.add(booking)
                db.session.commit()
            flash("Your booking request was submitted.", "success")
            return redirect(url_for("main.my_bookings"))
        except BookingValidationError as error:
            db.session.rollback()
            flash(str(error), "danger")

    from datetime import date

    return render_template("resource_detail.html", resource=resource, today=date.today().isoformat())


@main_bp.route("/bookings")
@login_required
def my_bookings():
    statement = db.select(Booking).where(Booking.user_id == current_user.id)
    bookings = db.session.execute(statement.order_by(Booking.booking_date.desc(), Booking.start_time.desc())).scalars().all()
    return render_template("bookings.html", bookings=bookings)


@main_bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    booking = db.session.get(Booking, booking_id)
    if booking is None:
        abort(404)
    if booking.user_id != current_user.id and current_user.role != "admin":
        abort(403)
    if booking.status not in ("Pending", "Approved"):
        flash("This booking can no longer be cancelled.", "warning")
        return redirect(url_for("main.my_bookings"))

    booking.status = "Cancelled"
    db.session.commit()
    flash("Booking cancelled.", "success")
    return redirect(url_for("main.my_bookings") if current_user.role != "admin" else url_for("main.admin_dashboard"))


@main_bp.route("/admin/bookings/<int:booking_id>/<action>", methods=["POST"])
@role_required("admin")
def decide_booking(booking_id, action):
    booking = db.session.get(Booking, booking_id)
    if booking is None:
        abort(404)
    if action not in ("approve", "reject"):
        abort(404)

    if not booking.resource.is_available:
        flash("Cannot approve: this resource is archived.", "danger")
        return redirect(url_for("main.admin_dashboard"))

    if booking.status != "Pending":
        flash("This booking request has already been decided.", "warning")
        return redirect(url_for("main.admin_dashboard"))

    with booking_resource_lock(booking.resource_id):
        db.session.refresh(booking)
        if not booking.resource.is_available:
            flash("Cannot approve: this resource is archived.", "danger")
            return redirect(url_for("main.admin_dashboard"))

        if booking.status != "Pending":
            flash("This booking request has already been decided.", "warning")
            return redirect(url_for("main.admin_dashboard"))

        if action == "approve":
            if has_conflict(
                booking.resource_id,
                booking.booking_date,
                booking.start_time,
                booking.end_time,
                exclude_booking_id=booking.id,
            ):
                flash("Cannot approve: another booking overlaps this time slot.", "danger")
                return redirect(url_for("main.admin_dashboard"))
            booking.status = "Approved"
        else:
            booking.status = "Rejected"

        booking.admin_comment = request.form.get("admin_comment", "").strip() or None
        db.session.commit()
    flash("Booking request updated.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main_bp.route("/admin/resources", methods=["GET", "POST"])
@role_required("admin")
def admin_resources():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        try:
            capacity = int(request.form.get("capacity", "0"))
        except ValueError:
            capacity = 0

        if len(name) < 2 or len(category) < 2 or len(location) < 2 or capacity < 1:
            flash("Enter valid resource details and a capacity of at least 1.", "danger")
        else:
            image_url = None
            image = request.files.get("image")
            if image and image.filename:
                try:
                    from app.services.storage_service import StorageError, upload_resource_image
                    image_url = upload_resource_image(image.stream, image.filename, image.mimetype)
                except StorageError as error:
                    flash(str(error), "danger")
                    db.session.rollback()
                    return redirect(url_for("main.admin_resources"))

            db.session.add(Resource(
                name=name,
                category=category,
                description=description,
                location=location,
                capacity=capacity,
                image_url=image_url,
            ))
            db.session.commit()
            flash("Resource created.", "success")
            return redirect(url_for("main.admin_resources"))

    resources = db.session.execute(db.select(Resource).order_by(Resource.name)).scalars().all()
    return render_template("admin_resources.html", resources=resources)


@main_bp.route("/admin/resources/<int:resource_id>/edit", methods=["POST"])
@role_required("admin")
def edit_resource(resource_id):
    resource = db.session.get(Resource, resource_id)
    if resource is None:
        abort(404)

    resource.name = request.form.get("name", resource.name).strip()
    resource.category = request.form.get("category", resource.category).strip()
    resource.description = request.form.get("description", resource.description).strip()
    resource.location = request.form.get("location", resource.location).strip()
    try:
        capacity = int(request.form.get("capacity", resource.capacity))
    except ValueError:
        capacity = resource.capacity

    if len(resource.name) < 2 or len(resource.category) < 2 or len(resource.location) < 2 or capacity < 1:
        flash("Resource details are invalid.", "danger")
        db.session.rollback()
        return redirect(url_for("main.admin_resources"))

    resource.capacity = capacity
    db.session.commit()
    flash("Resource updated.", "success")
    return redirect(url_for("main.admin_resources"))


@main_bp.route("/admin/resources/<int:resource_id>/restore", methods=["POST"])
@role_required("admin")
def restore_resource(resource_id):
    resource = db.session.get(Resource, resource_id)
    if resource is None:
        abort(404)
    resource.is_available = True
    db.session.commit()
    flash("Resource restored and available again.", "success")
    return redirect(url_for("main.admin_resources"))


@main_bp.route("/admin/resources/<int:resource_id>/delete", methods=["POST"])
@role_required("admin")
def delete_resource(resource_id):
    resource = db.session.get(Resource, resource_id)
    if resource is None:
        abort(404)
    if resource.bookings:
        resource.is_available = False
        db.session.commit()
        flash("Resource has bookings and was archived instead of deleted.", "warning")
    else:
        db.session.delete(resource)
        db.session.commit()
        flash("Resource deleted.", "success")
    return redirect(url_for("main.admin_resources"))


@main_bp.route("/admin/users", methods=["GET", "POST"])
@role_required("admin")
def admin_users():
    if request.method == "POST":
        user_id = request.form.get("user_id", type=int)
        action = request.form.get("action", "")
        user = db.session.get(User, user_id) if user_id else None

        if user is None:
            flash("User not found.", "danger")
        elif user.id == current_user.id:
            flash("You cannot disable or change your own account.", "danger")
        elif action == "disable":
            user.is_active = False
            db.session.commit()
            flash("User account disabled.", "success")
        elif action == "enable":
            user.is_active = True
            db.session.commit()
            flash("User account enabled.", "success")
        elif action in ("student", "teacher", "admin"):
            user.role = action
            db.session.commit()
            flash("User role updated.", "success")
        return redirect(url_for("main.admin_users"))

    users = db.session.execute(db.select(User).order_by(User.created_at.desc())).scalars().all()
    return render_template("admin_users.html", users=users)
