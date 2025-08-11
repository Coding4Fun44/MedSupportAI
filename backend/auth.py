from flask import Blueprint, render_template, request, flash, redirect, url_for, session, jsonify
from .models import User
from werkzeug.security import generate_password_hash, check_password_hash
from . import db
from flask_login import login_user, login_required, logout_user, current_user
from flask_cors import CORS, cross_origin


auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    user = User.query.filter_by(email=email).first()

    if user and check_password_hash(user.password, password):
        login_user(user, remember=False)
        return jsonify({"message": "Login successful", "user": user.first_name, "id": user.id}), 200
    else:
        return jsonify({"error": "Invalid email or password"}), 401


@auth.route('/signup', methods=['POST'])
def sign_up():
    data = request.get_json()
    
    email = data.get('email')
    first_name = data.get('firstName')
    last_name = data.get('lastName')
    password1 = data.get('password')
    password2 = data.get('confirmPassword')

    user = User.query.filter_by(email=email).first()

    if user:
        return jsonify({"error": "Email already exists."}), 400
    elif len(email) < 4:
        return jsonify({"error": "Email must be greater than 3 characters."}), 400
    elif len(first_name) < 2:
        return jsonify({"error": "First name must be greater than 1 character."}), 400
    elif password1 != password2:
        return jsonify({"error": "Passwords don't match."}), 400
    elif len(password1) < 7:
        return jsonify({"error": "Password must be at least 7 characters."}), 400
    else:
        new_user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=generate_password_hash(password1, method='pbkdf2:sha256')
        )
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user, remember=False)
        return jsonify({"message": "Account created!", "user": new_user.first_name, "id": new_user.id}), 201


@auth.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        password1 = request.form.get("password1")
        password2 = request.form.get("password2")
        if password1 != password2:
            flash('Passwords don\'t match.', category='error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            current_user.password = generate_password_hash(password1, method='pbkdf2:sha256')
            db.session.commit()
            flash('Password changed successfully!', category="success")
            return redirect(url_for('views.user_profile'))
    return render_template("change_password.html")


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    return jsonify({"message": "Successfully logged out!"}), 201