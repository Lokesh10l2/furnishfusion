from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from ..db import get_db
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or "@" not in email or len(password) < 8:
            flash("Enter a valid name and email. Password must contain at least 8 characters.", "error")
        else:
            try:
                db = get_db()
                cur = db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)", (name,email,generate_password_hash(password)))
                db.commit()
                session.clear()
                session["user"] = {"id":cur.lastrowid,"name":name,"email":email}
                flash("Your account is ready. Welcome to FurnishFusion!", "success")
                return redirect(url_for("main.home"))
            except Exception as exc:
                if "UNIQUE" in str(exc).upper(): flash("An account with this email already exists.", "error")
                else: raise
    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session["user"] = {"id":user["id"],"name":user["name"],"email":user["email"]}
            flash("Welcome back!", "success")
            return redirect(url_for("main.home"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")

@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("main.home"))
