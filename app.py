"""Authenticated Flask JSON API."""
import hmac
import logging
import os
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from gemini_github_bridge import GeminiGitHubBridge

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY") or os.urandom(32).hex()
app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_CONTENT_LENGTH", "1048576"))


def authorized():
    expected = os.getenv("API_AUTH_TOKEN")
    if not expected:
        return False
    supplied = request.headers.get("X-API-Key", "")
    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        supplied = auth[7:].strip()
    return bool(supplied) and hmac.compare_digest(supplied, expected)


@app.before_request
def protect_routes():
    if request.path != "/" and not authorized():
        return jsonify(error="Unauthorized; configure API_AUTH_TOKEN."), 401


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="Request body too large."), 413


@app.errorhandler(Exception)
def handle_error(error):
    logging.exception("API request failed")
    status = getattr(error, "status", None)
    if status == 404:
        return jsonify(error="GitHub resource not found."), 404
    return jsonify(error=str(error) if app.debug else "Request failed."), 500


def bridge(repo=None):
    return GeminiGitHubBridge(repo)


@app.get("/")
def health():
    return jsonify(status="ok", service="gemini-github-bridge")


@app.get("/repo/files")
def files():
    return jsonify(files=bridge(request.args.get("repo")).list_files(
        request.args.get("path", ""), request.args.get("ref")))


@app.get("/repo/read")
def read():
    path = request.args.get("path")
    if not path:
        return jsonify(error="path is required"), 400
    return jsonify(bridge(request.args.get("repo")).read_file(path, request.args.get("ref")))


@app.post("/repo/write")
def write():
    data = request.get_json(silent=True) or {}
    if any(k not in data for k in ("path", "content", "message")):
        return jsonify(error="path, content and message are required"), 400
    return jsonify(bridge(data.get("repo")).write_file(
        data["path"], data["content"], data["message"], data.get("branch")))


@app.post("/repo/delete")
def delete():
    data = request.get_json(silent=True) or {}
    if not data.get("path") or not data.get("message"):
        return jsonify(error="path and message are required"), 400
    return jsonify(bridge(data.get("repo")).delete_file(
        data["path"], data["message"], data.get("branch")))


@app.post("/ai/repo-task")
def repo_task():
    data = request.get_json(silent=True) or {}
    if not data.get("prompt"):
        return jsonify(error="prompt is required"), 400
    return jsonify(bridge(data.get("repo")).repo_task(
        data["prompt"], data.get("target_file"), data.get("action_mode", "analyze"),
        data.get("commit_message"), data.get("branch")))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
