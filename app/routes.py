from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
import os
from . import db, bcrypt
from .models import User
from flask import current_app as app

# Carpeta para subir fotos
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# RUTA PRINCIPAL / LOGIN
@app.route("/")
def home():
    return render_template("login.html")

# REGISTRO DE USUARIO
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = bcrypt.generate_password_hash(request.form["password"]).decode("utf-8")

        # Manejo opcional de foto de perfil
        file = request.files.get("profile_photo")
        profile_photo_filename = None
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            if not os.path.exists(UPLOAD_FOLDER):
                os.makedirs(UPLOAD_FOLDER)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            profile_photo_filename = filename

        # Crear usuario en la DB
        user = User(
            name=name,
            email=email,
            password=password,
            profile_photo=profile_photo_filename  # <--- coincide con tu DB
        )
        db.session.add(user)
        db.session.commit()

        flash("Usuario registrado con éxito", "success")
        return redirect(url_for("home"))

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    user = User.query.filter_by(email=email).first()

    if user and bcrypt.check_password_hash(user.password, password):
        session["user_id"] = user.id
        session["user_name"] = user.name
        # Si no hay foto, usar avatar por defecto
        session["user_photo"] = user.profile_photo if user.profile_photo else "images/avatar.png"

        flash(f"Bienvenido {user.name}", "success")
        return redirect(url_for("menu"))
    else:
        flash("Credenciales inválidas", "danger")
        return redirect(url_for("home"))

# MENU
@app.route("/menu")
def menu():
    user_id = session.get("user_id")
    user_name = session.get("user_name")
    user_photo = session.get("user_photo") or "images/img.jpg"

    if not user_id:
        flash("Debes iniciar sesión", "warning")
        return redirect(url_for("home"))

    users = User.query.all()
    return render_template("menu.html", users=users, current_user={"name": user_name, "photo": user_photo})

# BUSCAR USUARIO
@app.route("/buscar", methods=["GET"])
def buscar():
    email = request.args.get("email")
    if email:
        usuarios = User.query.filter(User.email.contains(email)).all()
    else:
        usuarios = User.query.all()
    return render_template("buscar.html", usuarios=usuarios)

# CONSULTAR USUARIO
@app.route("/consultar", methods=["GET"])
def consultar():
    user_id = request.args.get("user_id")
    usuario = User.query.get(user_id) if user_id else None
    return render_template("consultar.html", usuario=usuario)

# MODIFICAR USUARIO
@app.route("/modificar", methods=["GET", "POST"])
def modificar():
    user_id = request.args.get("user_id")
    usuario = User.query.get(user_id) if user_id else None

    if request.method == "POST" and usuario:
        name = request.form.get("name")
        new_password = request.form.get("new_password")

        if name:
            usuario.name = name
        if new_password:
            usuario.password = bcrypt.generate_password_hash(new_password).decode("utf-8")

        # Manejo de nueva foto opcional
        file = request.files.get("profile_photo")
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            if not os.path.exists(UPLOAD_FOLDER):
                os.makedirs(UPLOAD_FOLDER)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            usuario.profile_photo = filename

        db.session.commit()
        flash("Usuario actualizado con éxito", "success")
        return redirect(url_for("buscar"))

    return render_template("modificar.html", usuario=usuario)

# ELIMINAR USUARIO
@app.route("/eliminar", methods=["GET", "POST"])
def eliminar():
    user_id = request.args.get("user_id")
    usuario = User.query.get(user_id) if user_id else None

    if request.method == "POST" and usuario:
        db.session.delete(usuario)
        db.session.commit()
        flash("Usuario eliminado con éxito", "success")
        return redirect(url_for("buscar"))

    return render_template("eliminar.html", usuario=usuario)

# LOGOUT
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Has cerrado sesión correctamente", "success")
    return redirect(url_for("home"))
