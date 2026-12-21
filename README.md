# Student Management System

A small Flask and SQLite application for the Operating Systems Lab project on Git and source-code collaboration. It lets a user add student records and view the current list. The project intentionally keeps application functionality small so the team can focus on GitHub collaboration and AWS deployment.

## Features

- Add a student with a unique student ID, name, email, and course/program.
- View the student list.
- Validate required fields and report duplicate student IDs.
- Store records in a local SQLite database.
- Run a small automated test suite with Python's standard `unittest` module.

## Requirements

- Python 3.10 or later
- Git

## Run locally

From this directory, create and activate a virtual environment:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies and run the app:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>. The SQLite database is created under `instance/` automatically. Do not use Flask's development server for a public production deployment.

## Run tests

```bash
python -m unittest discover -s tests -v
```

The tests use a temporary database and do not alter your local student records.

## GitHub collaboration workflow

1. One team member creates a GitHub repository and pushes the initial project to `main`.
2. Each contributor creates a short-lived branch for a small feature, for example:

   ```bash
   git switch -c feature/student-form
   ```

3. Make a focused change, run the tests, then commit and push it:

   ```bash
   python -m unittest discover -s tests -v
   git add .
   git commit -m "Add student entry form"
   git push -u origin feature/student-form
   ```

4. Open a Pull Request against `main`. Review it with another group member, discuss the change, then merge it.
5. Repeat for the list page, validation/tests, or styling. Keep each contribution small and explainable.
6. For the required conflict demonstration, coordinate with the team and use a harmless text line in `README.md` (for example, the project subtitle). Have two feature branches change that same line differently. Merge one branch first, then merge the other and resolve the conflict in GitHub or locally. Keep the final wording accurate, run the tests, and commit the resolution. Do not create the conflict in application code or overwrite another member's work.
7. Capture evidence of branches, commits, Pull Requests, review, and conflict resolution for the report. Make sure the final, tested version is on `main` before deployment.

Never commit passwords, AWS access keys, private SSH keys, `.env` files, or real student personal information. Use fictional records for the lab demonstration.

## AWS deployment outline

The course project requires an approved Ubuntu EC2 instance, an S3 source backup, and appropriate IAM access. Confirm the instance size, region, permissions, and cost with your instructor before provisioning anything.

### EC2 application setup

1. Use an Ubuntu EC2 instance approved for the course. In its security group, allow SSH only from your current authorized IP and allow HTTP only as needed for the demonstration. Do not expose SQLite or other database ports.
2. Install Python, Git, and Nginx on the instance, then clone the team's GitHub repository. Use a GitHub deploy key or another instructor-approved method if a private repository needs access; never put a token in the clone URL or source files.
3. Create a virtual environment, install `requirements.txt`, and test the app. For a service process, use Gunicorn, for example:

   ```bash
   gunicorn --workers 2 --bind 127.0.0.1:8000 app:app
   ```

4. For a persistent demonstration deployment, configure Gunicorn as a `systemd` service and configure Nginx as a reverse proxy. Keep the SQLite database on the EC2 instance's persistent disk and ensure the service account can write to the `instance/` directory. Do not enable Flask debug mode on EC2.
5. Verify the app from an allowed browser and capture the deployed page. Document the commands and configuration used in your report.

### S3 source backup

Use an instructor-approved IAM role for the EC2 instance with access limited to the project backup bucket or prefix. If a role is not available, ask the instructor for the approved secure credential method. Do not store AWS keys in GitHub or the application.

Example backup commands (replace the bucket and archive name with approved values):

```bash
tar --exclude=.git --exclude=.venv --exclude=instance -czf student-management-system.tar.gz .
aws s3 cp student-management-system.tar.gz s3://YOUR-APPROVED-BUCKET/student-management-system/
aws s3 ls s3://YOUR-APPROVED-BUCKET/student-management-system/
```

Use a unique bucket name and check the current AWS charges. Do not upload a database containing real personal data. Stop the EC2 instance when not in use, but retain project resources until the instructor has completed evaluation.

## Project architecture

```text
Contributors
    | feature branches, commits, Pull Requests
    v
GitHub repository (main)
    | clone/pull tested final version
    v
Ubuntu EC2: Nginx -> Gunicorn -> Flask -> SQLite
    |
    +---- source archive ----> Amazon S3
             authorized by a restricted IAM role
```

## Scope and limitations

This is a classroom demonstration, not a production student-information system. It has no authentication, role management, edit/delete operations, or production-grade personal-data controls. Use only fictional demonstration data. For a public or real deployment, additional security, access control, privacy, backup, and operational work would be required.
