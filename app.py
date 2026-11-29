"""APP 1 - File Storage with Amazon S3.

Credentials are NOT written in this code. boto3 reads them automatically
from the EC2 instance profile (LabInstanceProfile).
"""
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

import config

app = Flask(__name__)
app.secret_key = "ukk-app1-s3"

s3 = boto3.client("s3", region_name=config.AWS_REGION)


@app.route("/")
def index():
    files = []
    error = None
    try:
        resp = s3.list_objects_v2(Bucket=config.BUCKET_NAME)
        for obj in resp.get("Contents", []):
            files.append({
                "name": obj["Key"],
                "size": f'{obj["Size"] / 1024:.1f} KB',
                "date": obj["LastModified"].strftime("%Y-%m-%d %H:%M"),
            })
    except (BotoCoreError, ClientError) as e:
        error = str(e)
    return render_template(
        "index.html",
        files=files,
        error=error,
        student=config.STUDENT_NAME,
        bucket=config.BUCKET_NAME,
        region=config.AWS_REGION,
    )


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")
    if not file or file.filename == "":
        flash("Please choose a file first.", "error")
        return redirect(url_for("index"))
    name = secure_filename(file.filename)
    try:
        s3.upload_fileobj(file, config.BUCKET_NAME, name)
        flash(f"File '{name}' uploaded to S3.", "success")
    except (BotoCoreError, ClientError) as e:
        flash(f"Upload failed: {e}", "error")
    return redirect(url_for("index"))


@app.route("/download/<path:key>")
def download(key):
    try:
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": config.BUCKET_NAME, "Key": key},
            ExpiresIn=300,
        )
        return redirect(url)
    except (BotoCoreError, ClientError) as e:
        flash(f"Download failed: {e}", "error")
        return redirect(url_for("index"))


@app.route("/delete/<path:key>", methods=["POST"])
def delete(key):
    try:
        s3.delete_object(Bucket=config.BUCKET_NAME, Key=key)
        flash(f"File '{key}' deleted.", "success")
    except (BotoCoreError, ClientError) as e:
        flash(f"Delete failed: {e}", "error")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return "APP1 OK"


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
