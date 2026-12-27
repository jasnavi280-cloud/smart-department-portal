from flask import Flask, jsonify
from db import get_db_connection
from flask import request
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=ENV_PATH, override=True)
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]

            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]

        if not token:
            return jsonify({"message": "Token is missing!"}), 401

        try:
            data = jwt.decode(
                token,
                app.config["SECRET_KEY"],
                algorithms=["HS256"]
            )

            request.current_user = data

        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Token has expired!"}), 401

        except jwt.InvalidTokenError:
            return jsonify({"message": "Invalid token!"}), 401

        return f(*args, **kwargs)

    return decorated
def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):

            user = request.current_user

            if user["role"] != required_role:
                return jsonify({
                    "message": "Access denied! Permission required."
                }), 403

            return f(*args, **kwargs)

        return decorated
    return decorator
@app.route("/")
def home():
    return jsonify({
        "message": "Smart College Portal Backend is Running!"
    })


@app.route("/test-db")
def test_db():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT DATABASE()")
        database = cursor.fetchone()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "MySQL Connected Successfully!",
            "database": database[0]
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500
@app.route("/students", methods=["POST"])
@token_required
@role_required("admin")
def add_student():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO students
        (student_id, name, email, year, semester)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            data["student_id"],
            data["name"],
            data.get("email"),
            data.get("year"),
            data.get("semester")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({"message": "Student added successfully!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/students", methods=["GET"])
@token_required
@role_required("admin")
def get_students():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(students)

    except Exception as e:
        return jsonify({"error": str(e)}), 500     
@app.route("/students/<student_id>", methods=["PUT"])
@token_required
@role_required("admin")
def update_student(student_id):
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        UPDATE students
        SET name=%s, email=%s, year=%s, semester=%s
        WHERE student_id=%s
        """

        values = (
            data["name"],
            data.get("email"),
            data.get("year"),
            data.get("semester"),
            student_id
        )

        cursor.execute(sql, values)
        connection.commit()

        updated = cursor.rowcount

        cursor.close()
        connection.close()

        if updated == 0:
            return jsonify({"message": "Student not found"}), 404

        return jsonify({"message": "Student updated successfully!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/students/<student_id>", methods=["DELETE"])
@token_required
@role_required("admin")
def delete_student(student_id):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
            (student_id,)
        )

        connection.commit()
        deleted = cursor.rowcount

        cursor.close()
        connection.close()

        if deleted == 0:
            return jsonify({"message": "Student not found"}), 404

        return jsonify({
            "message": "Student deleted successfully!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/faculty", methods=["POST"])
@token_required
@role_required("admin")
def add_faculty():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO faculty (faculty_id, name, email)
        VALUES (%s, %s, %s)
        """

        values = (
            data["faculty_id"],
            data["name"],
            data.get("email")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Faculty added successfully!"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/faculty", methods=["GET"])
@token_required
def get_faculty():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM faculty")
        faculty = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(faculty)

    except Exception as e:
        return jsonify({"error": str(e)}), 500    
@app.route("/faculty/<faculty_id>", methods=["PUT"])
@token_required
@role_required("admin")
def update_faculty(faculty_id):
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        UPDATE faculty
        SET name=%s, email=%s
        WHERE faculty_id=%s
        """

        values = (
            data["name"],
            data.get("email"),
            faculty_id
        )

        cursor.execute(sql, values)
        connection.commit()

        updated = cursor.rowcount

        cursor.close()
        connection.close()

        if updated == 0:
            return jsonify({"message": "Faculty not found"}), 404

        return jsonify({
            "message": "Faculty updated successfully!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/faculty/<faculty_id>", methods=["DELETE"])
@token_required
@role_required("admin")
def delete_faculty(faculty_id):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM faculty WHERE faculty_id = %s",
            (faculty_id,)
        )

        connection.commit()
        deleted = cursor.rowcount

        cursor.close()
        connection.close()

        if deleted == 0:
            return jsonify({"message": "Faculty not found"}), 404

        return jsonify({
            "message": "Faculty deleted successfully!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/subjects", methods=["POST"])
@token_required
@role_required("admin")
def add_subject():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO subjects
        (subject_code, subject_name, year, semester)
        VALUES (%s, %s, %s, %s)
        """

        values = (
            data["subject_code"],
            data["subject_name"],
            data.get("year"),
            data.get("semester")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Subject added successfully!"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/subjects", methods=["GET"])
@token_required
def get_subjects():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM subjects")
        subjects = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(subjects)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/subjects/<subject_code>", methods=["PUT"])
@token_required
@role_required("admin")
def update_subject(subject_code):
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        UPDATE subjects
        SET subject_name=%s, year=%s, semester=%s
        WHERE subject_code=%s
        """

        values = (
            data["subject_name"],
            data.get("year"),
            data.get("semester"),
            subject_code
        )

        cursor.execute(sql, values)
        connection.commit()

        updated = cursor.rowcount

        cursor.close()
        connection.close()

        if updated == 0:
            return jsonify({"message": "Subject not found"}), 404

        return jsonify({
            "message": "Subject updated successfully!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/subjects/<subject_code>", methods=["DELETE"])
@token_required
@role_required("admin")
def delete_subject(subject_code):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM subjects WHERE subject_code = %s",
            (subject_code,)
        )

        connection.commit()
        deleted = cursor.rowcount

        cursor.close()
        connection.close()

        if deleted == 0:
            return jsonify({"message": "Subject not found"}), 404

        return jsonify({
            "message": "Subject deleted successfully!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/marks", methods=["POST"])
@token_required
@role_required("faculty")
def add_marks():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO internal_marks
        (student_id, subject_code, cia1, cia2, assignment, component)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            data["student_id"],
            data["subject_code"],
            data.get("cia1"),
            data.get("cia2"),
            data.get("assignment"),
            data.get("component")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Internal marks added successfully!"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/marks", methods=["GET"])
@token_required
def get_marks():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM internal_marks")
        marks = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(marks)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/timetable", methods=["POST"])
@token_required
@role_required("admin")
def add_timetable():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO timetable
        (faculty_id, day, subject_name, year, semester,
         start_time, end_time, room_no)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            data.get("faculty_id"),
            data["day"],
            data["subject_name"],
            data.get("year"),
            data.get("semester"),
            data["start_time"],
            data["end_time"],
            data.get("room_no")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Timetable added successfully!"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/timetable", methods=["GET"])
@token_required
def get_timetable():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM timetable")
        timetable = cursor.fetchall()

        for row in timetable:
            for key, value in row.items():
                if value is not None and hasattr(value, "total_seconds"):
                    row[key] = str(value)

        cursor.close()
        connection.close()

        return jsonify(timetable)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/materials", methods=["POST"])
@token_required
@role_required("faculty")
def add_material():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO study_materials
        (title, subject_name, academic_year, file_name, file_path)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            data["title"],
            data.get("subject_name"),
            data.get("academic_year"),
            data.get("file_name"),
            data.get("file_path")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Study material added successfully!"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/materials", methods=["GET"])
@token_required
def get_materials():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM study_materials")
        materials = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(materials)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/syllabus", methods=["POST"])
@token_required
@role_required("admin")
def add_syllabus():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO syllabus
        (academic_year, semester, subject_name,
         unit1, unit2, unit3, unit4, unit5)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            data.get("academic_year"),
            data.get("semester"),
            data.get("subject_name"),
            data.get("unit1"),
            data.get("unit2"),
            data.get("unit3"),
            data.get("unit4"),
            data.get("unit5")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Syllabus added successfully!"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/syllabus", methods=["GET"])
@token_required
def get_syllabus():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM syllabus")
        syllabus = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(syllabus)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/notifications", methods=["POST"])
@token_required
@role_required("admin")
def add_notification():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
        INSERT INTO notifications
        (title, message, audience, notification_date)
        VALUES (%s, %s, %s, %s)
        """

        values = (
            data["title"],
            data["message"],
            data.get("audience"),
            data.get("notification_date")
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Notification added successfully!"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/notifications", methods=["GET"])
@token_required
def get_notifications():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM notifications ORDER BY created_at DESC"
        )

        notifications = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(notifications)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/register-user", methods=["POST"])
@token_required
@role_required("admin")
def register_user():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        hashed_password = generate_password_hash(data["password"])

        sql = """
        INSERT INTO users (user_id, password_hash, role)
        VALUES (%s, %s, %s)
        """

        values = (
            data["user_id"],
            hashed_password,
            data["role"]
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({"message": "User created successfully!"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE user_id = %s",
            (data["user_id"],)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(
            user["password_hash"], data["password"]
        ):
            token = jwt.encode({
                "user_id": user["user_id"],
                "role": user["role"],
                "exp": datetime.now(timezone.utc) + timedelta(hours=2)
            }, app.config["SECRET_KEY"], algorithm="HS256")

            return jsonify({
                "message": "Login successful!",
                "user_id": user["user_id"],
                "role": user["role"],
                "token": token
            }), 200

        return jsonify({
            "message": "Invalid user ID or password"
        }), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500
if __name__ == "__main__":
    app.run(debug=True)