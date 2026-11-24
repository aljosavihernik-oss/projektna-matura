import subprocess
from pathlib import Path


def dodaj_podnapise(pot_videa, pot_podnapisov, izhodna_pot):

    pot_videa = Path(pot_videa).resolve()
    pot_podnapisov = Path(pot_podnapisov).resolve()
    izhodna_pot = Path(izhodna_pot).resolve()

    stil = (
        "FontName=Arial,"
        "FontSize=22,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H002C1D13,"
        "BackColour=&H802C1D13,"
        "BorderStyle=3,"
        "Outline=3,"
        "Shadow=0,"
        "Alignment=2,"
        "MarginV=25"
    )

    ukaz = [
        "ffmpeg", "-y",
        "-i", str(pot_videa),
        "-vf",
        f"subtitles='{pot_podnapisov.name}':force_style='{stil}'",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-c:a", "copy",
        str(izhodna_pot)
    ]

    subprocess.run(
        ukaz,
        cwd=pot_podnapisov.parent,
        check=True
    )

    print("Podnapisi so uspesno dodani!")


if __name__ == "__main__":

    pot = input("Vnesi pot do videoposnetka: ").strip().strip('"')

    video = Path(pot)
    podnapisi = video.with_suffix(".srt")
    izhod = video.with_name("video_s_podnapisi.mp4")

    dodaj_podnapise(video, podnapisi, izhod)