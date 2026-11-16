from pathlib import Path
from moviepy import VideoFileClip, concatenate_videoclips


def zdruzi_posnetke(poti_posnetkov, izhodna_pot):
    posnetki = []
    koncni_video = None

    try:
        for pot in poti_posnetkov:
            posnetek = VideoFileClip(str(pot))
            posnetki.append(posnetek)

        if not posnetki:
            raise ValueError("Ni posnetkov za montažo.")

        koncni_video = concatenate_videoclips(
            posnetki,
            method="compose"
        )

        Path(izhodna_pot).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        koncni_video.write_videofile(
            str(izhodna_pot),
            codec="libx264",
            audio_codec="aac"
        )

    finally:
        if koncni_video is not None:
            koncni_video.close()

        for posnetek in posnetki:
            posnetek.close()