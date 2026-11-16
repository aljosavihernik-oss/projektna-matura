from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from pathlib import Path
from uuid import uuid4

app = Flask(__name__)
UPLOAD_FOLDER = Path(__file__).resolve().parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///spomini.db"

db = SQLAlchemy(app)
class Posnetek(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(36), nullable=False)
    skupina = db.Column(db.String(30), nullable=False)
    vprasanje = db.Column(db.Integer, nullable=False)
    datoteka = db.Column(db.String(100), nullable=False)


@app.route("/")
def home():
    return render_template("index.html")
@app.route("/upload", methods=["POST"])
def upload_video():

    video = request.files.get("video")
    session_id = request.form.get("session_id")
    skupina = request.form.get("skupina")
    vprasanje = request.form.get("vprasanje")
    if not session_id or not skupina or not vprasanje:
        return jsonify(error="Manjkajo podatki o posnetku."), 400

    if skupina not in ["stars", "sorojenec", "stariStarsi", "partner", "prijatelj", "drugo"]:
        return jsonify(error="Neveljavna skupina."), 400

    try:
        vprasanje = int(vprasanje)
    except ValueError:
        return jsonify(error="Številka vprašanja ni veljavna."), 400

    if vprasanje not in range(1, 6):
        return jsonify(error="Vprašanje mora biti med 1 in 5."), 400
    
    

    if video is None or not video.filename:
        return jsonify(error="Videoposnetek manjka."), 400

    koncnica = Path(video.filename).suffix.lower()

    if koncnica not in [".webm", ".mp4"]:
        return jsonify(error="Nepodprt videoformat."), 400

    ime_datoteke = f"{uuid4().hex}{koncnica}"

    pot = UPLOAD_FOLDER / ime_datoteke

    video.save(pot)
    nov_posnetek = Posnetek(
    session_id=session_id,
    skupina=skupina,
    vprasanje=vprasanje,
    datoteka=ime_datoteke
)

    db.session.add(nov_posnetek)
    db.session.commit()
    

    return jsonify(success=True, filename=ime_datoteke)
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)