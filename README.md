# ukk-app1-s3

APP 1 for Mini UKK Class X TKJ 2026 - Module 2.
A simple Flask web app to upload, list, download, and delete files in an **Amazon S3** bucket.

- Port: **8000** (listens on `127.0.0.1` only, use Nginx as reverse proxy)
- AWS credentials: taken automatically from the EC2 instance profile (**LabInstanceProfile**). Do not put access keys in the code.

## Setup

```bash
sudo apt install -y python3-venv
cd ~/ukk-app1-s3
python3 -m venv venv
venv/bin/pip install -r requirements.txt
nano config.py      # set STUDENT_NAME and BUCKET_NAME
venv/bin/python app.py
```

Test: `curl http://127.0.0.1:8000/health` → `APP1 OK`
