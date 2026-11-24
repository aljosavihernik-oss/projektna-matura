from app import app, db, Posnetek, UPLOAD_FOLDER, OUTPUT_FOLDER
from montaza import zdruzi_posnetke

with app.app_context():

    # Poisci zadnje snemalne seje
    posnetki = Posnetek.query.order_by(Posnetek.id.desc()).all()

    seje = {}

    for posnetek in posnetki:
        odgovori = seje.setdefault(posnetek.session_id, {})
        odgovori.setdefault(posnetek.vprasanje, posnetek.datoteka)

    # Izberi zadnjo popolno sejo s petimi odgovori
    for session_id, odgovori in seje.items():

        if all(i in odgovori for i in range(1, 6)):
            poti = [
                UPLOAD_FOLDER / odgovori[i]
                for i in range(1, 6)
            ]

            if all(pot.is_file() for pot in poti):
                break
    else:
        raise ValueError("Ni popolne seje s petimi posnetki.")

    print("Izbrani posnetki:")

    for pot in poti:
        print(pot.name)

    izhod = OUTPUT_FOLDER / "test_koncni_video.mp4"

    zdruzi_posnetke(poti, izhod)

    print("Montaza je koncana!")
    print(izhod)