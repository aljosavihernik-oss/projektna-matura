from faster_whisper import WhisperModel

# Nalaganje AI modela
model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8"
)

def prepoznaj_govor(pot_videa):

    segments, info = model.transcribe(
    pot_videa,
    language="sl",
    beam_size=5,
    vad_filter=True,
    vad_parameters={
        "min_silence_duration_ms": 500,
        "speech_pad_ms": 300
    },
    word_timestamps=True,
    condition_on_previous_text=False
)

    rezultati = []

    for segment in segments:

        rezultati.append({
            "zacetek": segment.start,
            "konec": segment.end,
            "besedilo": segment.text.strip()
        })

        print(
            f"[{segment.start:.2f}s - {segment.end:.2f}s] "
            f"{segment.text}"
        )

    return rezultati


if __name__ == "__main__":
    pot = input("Vnesi pot do videoposnetka: ")
    prepoznaj_govor(pot)