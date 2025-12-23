from flask import Flask, request, jsonify
import mysql.connector
import re
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from datetime import timedelta

app = Flask(__name__)
CORS(app)

app.config["JWT_SECRET_KEY"] = "DeepAlgorithms"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=10)

bcrypt = Bcrypt(app)
jwt = JWTManager(app)

db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "flask_auth"
}

def get_user():
    return mysql.connector.connect(**db_config)

def validate_email(email):
    return "@" in email and "deepalgorithms" in email and email.endswith(".com")

def validate_password(password):
    return (
        len(password) >= 8 and
        re.search(r"[A-Z]", password) and
        re.search(r"[a-z]", password) and
        re.search(r"[0-9]", password) and
        re.search(r"[!@#$%^&*()]", password)
    )

@app.route("/", methods=["GET"])
def index():
    return jsonify({"message": "Hello Priyanshu Server is Live"}), 200

@app.route("/api/auth/signup", methods=["POST"])
def signup():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not all([name, email, password]):
        return jsonify({"error": "All fields are required"}), 400

    if not validate_email(email):
        return jsonify({"error": "Invalid Email"}), 400

    if not validate_password(password):
        return jsonify({"error": "Invalid Password"}), 400

    hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

    try:
        conn = get_user()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_pw)
        )
        conn.commit()
        cur.close()
        conn.close()
    except mysql.connector.Error:
        return jsonify({"error": "User already exists"}), 400

    return jsonify({"message": "User successfully registered"}), 201

@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    conn = get_user()  
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()

    if not user or not bcrypt.check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=user["email"])
    return jsonify({"access_token": token}), 200

@app.route("/api/auth/verify", methods=["GET"])
@jwt_required()
def verify():
    return jsonify({"logged_in_as": get_jwt_identity()}), 200

if __name__ == "__main__":
    app.run(debug=True)
