from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from transformers import pipeline
import os

app = Flask(__name__)
CORS(app)

# Load summarization model
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

NOTES_FILE = "notes.txt"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/summarize', methods=['POST'])
def summarize():
    try:
        data = request.get_json()
        text = data.get('text', '')
        if not text.strip():
            return jsonify({'summary': 'No text provided.'})
        summary = summarizer(text, max_length=100, min_length=30, do_sample=False)
        return jsonify({'summary': summary[0]['summary_text']})
    except Exception as e:
        return jsonify({'summary': f'Error: {str(e)}'})

# ✅ Save note to file
@app.route('/save', methods=['POST'])
def save_note():
    try:
        data = request.get_json()
        note = data.get("text", "").strip()
        if not note:
            return jsonify({"message": "Empty note not saved."})

        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(note + "\n")
        return jsonify({"message": "Note saved successfully!"})
    except Exception as e:
        return jsonify({"message": f"Error saving note: {str(e)}"})

# ✅ View all saved notes
@app.route("/notes")
def view_notes():
    notes = []
    if os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            notes = [line.strip() for line in f.readlines() if line.strip()]
    return render_template("notes.html", notes=notes)

if __name__ == "__main__":
    app.run(debug=True)
