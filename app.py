import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "local-development-only"),
        DATABASE=os.environ.get(
            "STUDENT_DATABASE", str(Path(app.instance_path) / "students.sqlite3")
        ),
    )

    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    @contextmanager
    def get_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def initialize_database():
        with get_db() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    course TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    initialize_database()

    @app.get("/")
    def index():
        with get_db() as db:
            students = db.execute(
                "SELECT id, student_id, full_name, email, course, created_at "
                "FROM students ORDER BY id DESC"
            ).fetchall()
        return render_template("index.html", students=students)

    @app.post("/students")
    def add_student():
        student_id = request.form.get("student_id", "").strip()
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()

        if not all((student_id, full_name, email, course)):
            flash("Please complete all fields.", "error")
            return redirect(url_for("index"))

        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO students (student_id, full_name, email, course) "
                    "VALUES (?, ?, ?, ?)",
                    (student_id, full_name, email, course),
                )
        except sqlite3.IntegrityError:
            flash("That student ID is already in use.", "error")
            return redirect(url_for("index"))

        flash(f"Student {full_name} was added.", "success")
        return redirect(url_for("index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
