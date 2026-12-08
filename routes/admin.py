import os
import uuid
from decimal import Decimal, InvalidOperation
from functools import wraps

from flask import (
    Blueprint, render_template, request, redirect, url_for, session, abort,
    current_app
)
from db import get_db_connection

admin = Blueprint("admin", __name__)

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def admin_required(view):
    """Only let logged-in admins through.

    The admin flag is re-checked in the database on every request, so
    removing someone's admin rights takes effect right away.
    """

    @wraps(view)
    def wrapped(*args, **kwargs):

        if "customer_id" not in session:
            return redirect(url_for("customers.login", next=request.path))

        connection = get_db_connection()

        if connection is None:
            return "<h1>Database connection failed!</h1>"

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT is_admin FROM Customer WHERE customer_ID = %s",
            (session["customer_id"],)
        )

        customer = cursor.fetchone()

        cursor.close()
        connection.close()

        is_admin = bool(customer and customer["is_admin"])
        session["is_admin"] = is_admin

        if not is_admin:
            abort(403)

        return view(*args, **kwargs)

    return wrapped


@admin.route("/")
@admin_required
def dashboard():
    return render_template("admin/dashboard.html")


@admin.route("/pcs/new", methods=["GET", "POST"])
@admin_required
def add_pc():

    error = None
    form = {}

    if request.method == "POST":

        form = {
            "model_name": request.form.get("model_name", "").strip(),
            "price": request.form.get("price", "").strip(),
            "type": request.form.get("type", "").strip(),
            "specs": request.form.get("specs", "").strip(),
            "description": request.form.get("description", "").strip(),
            "promo_text": request.form.get("promo_text", "").strip(),
            "is_featured": request.form.get("is_featured") == "1",
        }

        image = request.files.get("image")
        has_image = image is not None and image.filename != ""

        try:
            price = Decimal(form["price"])
        except InvalidOperation:
            price = None

        required = ["model_name", "price", "type", "specs", "description"]

        if not all(form[field] for field in required):
            error = "Please fill in all required fields."

        elif price is None or not price.is_finite() or price <= 0:
            error = "Price must be a number greater than 0."

        elif has_image and not allowed_image(image.filename):
            error = "Image must be a PNG, JPG or WEBP file."

        else:
            connection = get_db_connection()

            if connection is None:
                error = "Could not connect to the database."

            else:
                image_filename = save_image(image) if has_image else None

                cursor = connection.cursor()

                cursor.execute("""
                    INSERT INTO PC
                    (model_name, price, specs, type, promo_text, description,
                     image, is_featured)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    form["model_name"],
                    price,
                    form["specs"],
                    form["type"],
                    form["promo_text"] or None,
                    form["description"],
                    image_filename,
                    form["is_featured"]
                ))

                connection.commit()
                pc_id = cursor.lastrowid

                cursor.close()
                connection.close()

                return redirect(url_for("products.pc_details", pc_id=pc_id))

    return render_template("admin/add_pc.html", error=error, form=form)


@admin.route("/users")
@admin_required
def users():
    connection = get_db_connection()

    if connection is None:
        return "<h1>Database connection failed!</h1>"

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT customer_ID, first_Name, last_Name, email, phone, is_admin
        FROM Customer
        ORDER BY customer_ID
    """)

    customers = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("admin/users.html", customers=customers)


@admin.route("/users/<int:customer_id>/admin", methods=["POST"])
@admin_required
def set_admin(customer_id):

    # Admins can't change their own role, so nobody locks themselves out
    if customer_id == session["customer_id"]:
        abort(400)

    make_admin = request.form.get("is_admin") == "1"

    connection = get_db_connection()

    if connection is None:
        return "<h1>Database connection failed!</h1>"

    cursor = connection.cursor()

    cursor.execute(
        "UPDATE Customer SET is_admin = %s WHERE customer_ID = %s",
        (make_admin, customer_id)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("admin.users"))


def image_extension(filename):
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def allowed_image(filename):
    return image_extension(filename) in ALLOWED_IMAGE_EXTENSIONS


def save_image(image):
    """Save an uploaded image to static/images/ and return its filename."""
    # Name files by a random ID so uploads never overwrite each other
    filename = f"{uuid.uuid4().hex}.{image_extension(image.filename)}"
    image.save(os.path.join(current_app.static_folder, "images", filename))
    return filename
