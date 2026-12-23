# Fischel: Placement Portal

A campus placement portal where companies post drives, students apply, and admins oversee the process. Built with Flask, SQLAlchemy, Celery and Redis, with a JavaScript front end.

![Fischel home page](docs/home.png)

## Features

- **Students:** register, upload a resume, apply to drives, track applications and respond to offers.
- **Companies:** create and close placement drives, review applicants and update their status.
- **Admins:** approve companies and drives, manage students and view placement statistics.
- **Background jobs:** daily reminder emails, a monthly report for the admin, and CSV exports.
- **Caching:** Redis.

## Run it locally

You need Python 3 and a running Redis server.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
mkdir -p instance
```

To send email, set a Gmail address and an [app password](https://support.google.com/accounts/answer/185833). Never commit these.

```bash
export MAIL_USERNAME="you@gmail.com"
export MAIL_PASSWORD="your-app-password"
```

Then run each of these in its own terminal, with the virtual environment active and the variables set:

```bash
python app.py
celery -A app.celery worker --loglevel=info
celery -A app.celery beat --loglevel=info
```

Open http://127.0.0.1:5000. A default admin is created on first run; its login is set at the bottom of `app.py`. Change it before using the app for anything real.

To trigger the reminder and report emails by hand, visit http://localhost:5000/test-scheduled-jobs.

The API is described in `api.yaml`, and the full write-up is in the project report PDF.

Built by Antareep Ghosh for the IIT Madras BS in Data Science and Applications.
