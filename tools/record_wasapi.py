"""Enregistre la sortie WASAPI de test. Necessite PyAudioWPatch."""
import argparse
import json
import time
import wave
from pathlib import Path

import pyaudiowpatch as pyaudio


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--seconds", type=float, default=15)
    parser.add_argument("--device", type=int, help="indice WASAPI loopback, sinon sortie par defaut")
    parser.add_argument("--clock-log", type=Path, help="journal JSON de l'horloge hote au demarrage du flux")
    args = parser.parse_args()
    if not 0 < args.seconds <= 120:
        parser.error("--seconds doit etre compris entre 0 et 120")
    frames_per_buffer = 1024
    with pyaudio.PyAudio() as audio:
        device = (audio.get_default_wasapi_loopback() if args.device is None
                  else audio.get_device_info_by_index(args.device))
        if not device["isLoopbackDevice"]:
            parser.error("choisir une entree WASAPI loopback")
        rate = int(device["defaultSampleRate"])
        channels = int(device["maxInputChannels"])
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("xb") as file, wave.open(file, "wb") as recording:
            recording.setparams((channels, audio.get_sample_size(pyaudio.paInt16), rate, 0, "NONE", "not compressed"))
            stream = audio.open(format=pyaudio.paInt16, channels=channels, rate=rate, input=True,
                                input_device_index=int(device["index"]), frames_per_buffer=frames_per_buffer,
                                start=False)
            try:
                before_ns = time.time_ns()
                stream.start_stream()
                after_ns = time.time_ns()
                if args.clock_log is not None:
                    with args.clock_log.open("x", encoding="utf-8") as clock_log:
                        json.dump({"start_before_ns": before_ns, "start_after_ns": after_ns,
                                   "rate": rate, "frames_per_buffer": frames_per_buffer}, clock_log)
                remaining = round(rate * args.seconds)
                while remaining:
                    count = min(frames_per_buffer, remaining)
                    recording.writeframesraw(stream.read(count))
                    remaining -= count
            finally:
                stream.close()
    print(f"{args.out} : {rate} Hz, {channels} canaux, {args.seconds:g} s")


if __name__ == "__main__":
    main()
