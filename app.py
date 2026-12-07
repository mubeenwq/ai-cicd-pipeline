import os
from datetime import datetime, timezone
from flask import Flask, jsonify, request

app = Flask(__name__)

APP_NAME = "Notes API"
APP_DESCRIPTION = "Notes REST API v1.0 - Starter Edition"


@app.before_request
def verify_api_key():
    """Require X-API-Key header on /notes routes when API_KEY env var is set."""
    expected_key = os.environ.get("API_KEY", "").strip()
    if not expected_key or request.path == "/health":
        return None
    provided_key = request.headers.get("X-API-Key", "")
    if provided_key != expected_key:
        return jsonify({"error": "Unauthorized: invalid or missing API key."}), 401
    return None

# In-memory store for starter lab simplicity
_notes = [
    {
        "id": 1,
        "title": "Welcome Note",
        "content": "This is your starter CI/CD Notes API.",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
]
_next_id = 2


@app.route("/health", methods=["GET"])
def health_check():
    """Return service health status."""
    return jsonify({"status": "ok", "app": APP_NAME, "description": APP_DESCRIPTION}), 200


@app.route("/notes", methods=["GET"])
def list_notes():
    """Return all notes."""
    return jsonify({"notes": _notes, "count": len(_notes)}), 200


@app.route("/notes", methods=["POST"])
def create_note():
    """Create a new note."""
    global _next_id
    data = request.get_json(silent=True) or {}
    if "title" not in data or "content" not in data:
        return jsonify({"error": "Both 'title' and 'content' are required."}), 400

    note = {
        "id": _next_id,
        "title": str(data["title"]),
        "content": str(data["content"]),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _notes.append(note)
    _next_id += 1
    return jsonify(note), 201


@app.route("/notes/search", methods=["GET"])
def search_notes():
    """Search notes by case-insensitive keyword in title or content."""
    query = (request.args.get("q") or "").strip()
    if not query:
        return jsonify({"error": "Query parameter 'q' is required."}), 400

    keyword = query.lower()
    matches = [
        note
        for note in _notes
        if keyword in note["title"].lower() or keyword in note["content"].lower()
    ]
    return jsonify({"query": query, "notes": matches, "count": len(matches)}), 200


@app.route("/notes/<int:note_id>", methods=["GET"])
def get_note(note_id):
    """Fetch a single note by ID."""
    for note in _notes:
        if note["id"] == note_id:
            return jsonify(note), 200
    return jsonify({"error": f"Note {note_id} not found."}), 404


@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    """Delete a note by ID."""
    global _notes
    for index, note in enumerate(_notes):
        if note["id"] == note_id:
            deleted = _notes.pop(index)
            return jsonify({"deleted": deleted["id"]}), 200
    return jsonify({"error": f"Note {note_id} not found."}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
