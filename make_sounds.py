import wave
import math
import struct
import os

os.makedirs("sounds", exist_ok=True)

def create_sound(filename, freq):
    sample_rate = 44100
    duration = 0.35

    with wave.open(f"sounds/{filename}", "w") as wav:
        wav.setparams((1, 2, sample_rate, 0, "NONE", "not compressed"))
        for i in range(int(sample_rate * duration)):
            value = int(32767 * math.sin(2 * math.pi * freq * i / sample_rate))
            wav.writeframes(struct.pack("<h", value))

create_sound("move.wav", 440)
create_sound("capture.wav", 330)
create_sound("win.wav", 660)
create_sound("lose.wav", 220)

print("✅ All sound files created successfully")
