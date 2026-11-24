from pathlib import Path
from prepoznava_govora import prepoznaj_govor


def formatiraj_cas(sekunde):

    milisekunde = round(sekunde * 1000)

    ure = milisekunde // 3600000
    minute = (milisekunde // 60000) % 60
    sekunde = (milisekunde // 1000) % 60
    ms = milisekunde % 1000

    return f"{ure:02}:{minute:02}:{sekunde:02},{ms:03}"


def ustvari_podnapise(pot_videa, izhodna_pot):

    segmenti = prepoznaj_govor(str(pot_videa))

    with open(izhodna_pot, "w", encoding="utf-8") as datoteka:

        for i, segment in enumerate(segmenti, start=1):

            zacetek = formatiraj_cas(segment["zacetek"])
            konec = formatiraj_cas(segment["konec"])

            datoteka.write(f"{i}\n")
            datoteka.write(f"{zacetek} --> {konec}\n")
            datoteka.write(f'{segment["besedilo"]}\n\n')

    print("Podnapisi so uspesno ustvarjeni!")
    print(izhodna_pot)


if __name__ == "__main__":

    pot = input("Vnesi pot do videoposnetka: ").strip().strip('"')

    izhod = Path(pot).with_suffix(".srt")

    ustvari_podnapise(pot, izhod)