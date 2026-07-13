import os
import uuid
import shutil
import threading
import traceback

from flask import Flask, request, jsonify, send_from_directory, send_file

from pipeline.generate import generate_video

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JOBS_DIR = os.path.join(BASE_DIR, "jobs")
STATIC_DIR = os.path.join(BASE_DIR, "static")
os.makedirs(JOBS_DIR, exist_ok=True)

app = Flask(__name__, static_folder=None)

JOBS = {}
JOBS_LOCK = threading.Lock()

MAX_SCRIPT_CHARS = 4000


def _set_job(job_id, **kwargs):
    with JOBS_LOCK:
        JOBS[job_id].update(kwargs)


def _run_job(job_id, script, title):
    job_dir = os.path.join(JOBS_DIR, job_id)

    def progress_cb(frac, msg):
        _set_job(job_id, progress=frac, message=msg)

    try:
        _set_job(job_id, status="processing", progress=0.0, message="Starting")
        video_path = generate_video(script, title, job_dir, progress_cb=progress_cb)
        _set_job(job_id, status="done", progress=1.0, message="Done", video_path=video_path)
    except Exception as e:
        traceback.print_exc()
        _set_job(job_id, status="error", message=str(e))


@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(STATIC_DIR, filename)


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    script = (data.get("script") or "").strip()
    title = (data.get("title") or "").strip()

    if not script:
        return jsonify({"error": "Script is required"}), 400
    if len(script) > MAX_SCRIPT_CHARS:
        return jsonify({"error": f"Script must be under {MAX_SCRIPT_CHARS} characters"}), 400

    job_id = uuid.uuid4().hex[:12]
    with JOBS_LOCK:
        JOBS[job_id] = {"status": "queued", "progress": 0.0, "message": "Queued"}

    thread = threading.Thread(target=_run_job, args=(job_id, script, title), daemon=True)
    thread.start()

    return jsonify({"job_id": job_id})


@app.route("/api/status/<job_id>")
def api_status(job_id):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if not job:
        return jsonify({"error": "Unknown job"}), 404
    resp = {k: v for k, v in job.items() if k != "video_path"}
    resp["job_id"] = job_id
    if job.get("status") == "done":
        resp["video_url"] = f"/api/video/{job_id}"
    return jsonify(resp)


@app.route("/api/video/<job_id>")
def api_video(job_id):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if not job or job.get("status") != "done":
        return jsonify({"error": "Video not ready"}), 404
    return send_file(job["video_path"], mimetype="video/mp4")


@app.route("/api/jobs/<job_id>", methods=["DELETE"])
def api_delete_job(job_id):
    with JOBS_LOCK:
        job = JOBS.pop(job_id, None)
    job_dir = os.path.join(JOBS_DIR, job_id)
    shutil.rmtree(job_dir, ignore_errors=True)
    return jsonify({"deleted": bool(job)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
