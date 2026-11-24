from flask import Flask, render_template, request, jsonify, send_from_directory, url_for
from flask_sqlalchemy import SQLAlchemy
from pathlib import Path
from uuid import uuid4
from montaza import zdruzi_posnetke


app = Flask(__name__)

# Mapa za originalne posnetke
UPLOAD_FOLDER = Path(__file__).resolve().parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

# Mapa za koncne obdelane videoposnetke
OUTPUT_FOLDER = Path(__file__).resolve().parent / "outputs"
OUTPUT_FOLDER.mkdir(exist_ok=True)

# Podatkovna baza
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///spomini.db"

db = SQLAlchemy(app)


class Posnetek(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(36), nullable=False)
    skupina = db.Column(db.String(30), nullable=False)
    vprasanje = db.Column(db.Integer, nullable=False)
    datoteka = db.Column(db.String(100), nullable=False)


# Zacetna stran
@app.route("/")
def home():
    return render_template("index.html")


# Shranjevanje posameznih videoposnetkov
@app.route("/upload", methods=["POST"])
def upload_video():

    video = request.files.get("video")
    session_id = request.form.get("session_id")
    skupina = request.form.get("skupina")
    vprasanje = request.form.get("vprasanje")

    if not session_id or not skupina or not vprasanje:
        return jsonify(error="Manjkajo podatki o posnetku."), 400

    if skupina not in [
        "stars",
        "sorojenec",
        "stariStarsi",
        "partner",
        "prijatelj",
        "drugo"
    ]:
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

    return jsonify(
        success=True,
        filename=ime_datoteke
    )


# AI montaza vseh petih odgovorov
@app.route("/montaza", methods=["POST"])
def montaza_videa():

    podatki = request.get_json(silent=True) or {}

    session_id = podatki.get("session_id")

    if not session_id:
        return jsonify(error="Manjka session ID."), 400

    # Pridobivanje posnetkov iz podatkovne baze
    posnetki = Posnetek.query.filter_by(
        session_id=session_id
    ).order_by(
        Posnetek.vprasanje.asc(),
        Posnetek.id.desc()
    ).all()

    # Za vsako vprasanje vzamemo zadnji posnetek
    izbrani_posnetki = {}

    for posnetek in posnetki:

        if posnetek.vprasanje not in izbrani_posnetki:

            izbrani_posnetki[posnetek.vprasanje] = posnetek

    # Preverjanje vseh petih odgovorov
    if not all(i in izbrani_posnetki for i in range(1, 6)):
        return jsonify(
            error="Manjka kateri od petih odgovorov."
        ), 400

    # Priprava poti do posnetkov
    poti_posnetkov = [
        UPLOAD_FOLDER / izbrani_posnetki[i].datoteka
        for i in range(1, 6)
    ]

    # Preverjanje obstoja datotek
    for pot in poti_posnetkov:

        if not pot.is_file():
            return jsonify(
                error="Eden izmed videoposnetkov manjka."
            ), 404

    # Ime koncnega videoposnetka
    ime_videa = f"{uuid4().hex}.mp4"

    izhodna_pot = OUTPUT_FOLDER / ime_videa

    try:

        print("Zacenjam AI montazo videa...")

        # Odstranjevanje tisine, zdruzevanje
        # in dodajanje podnapisov
        zdruzi_posnetke(
            poti_posnetkov,
            izhodna_pot
        )

        # Preverjanje koncnega videa
        if not izhodna_pot.is_file() or izhodna_pot.stat().st_size == 0:
            raise RuntimeError("Koncni video ni bil ustvarjen.")

        print("AI montaza je uspesno koncana!")

        return jsonify(
            success=True,
            filename=ime_videa,
            download_url=url_for(
                "prenesi_video",
                filename=ime_videa
            )
        )

    except Exception:

        app.logger.exception("Napaka pri AI montazi")

        # Odstranimo morebitno nedokoncano datoteko
        izhodna_pot.unlink(missing_ok=True)

        return jsonify(
            error="Napaka pri montaži videoposnetka."
        ), 500


# Prenos koncnega videoposnetka
@app.route("/download/<filename>")
def prenesi_video(filename):

    return send_from_directory(
        OUTPUT_FOLDER,
        filename,
        as_attachment=True,
        download_name="trenutki_za_vedno.mp4"
    )


# Ustvarjanje podatkovne baze
with app.app_context():
    db.create_all()


# Zagon aplikacije
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)