#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Speech-to-Text (STT) Module using Faster-Whisper.
Supports Spanish ("es") and English ("en").
"""

import os
import wave
import sys

try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    FASTER_WHISPER_AVAILABLE = False
    print("[STT Warning] 'faster_whisper' module not installed. Run 'pip install faster-whisper'.")

class STTEngine:
    def __init__(self, model_size="base", language="es", device="cpu", compute_type="int8"):
        """
        Initialize Faster-Whisper STT Engine.
        :param model_size: 'tiny', 'base', 'small', or 'medium'. Use 'base' for multi-language.
        :param language: Language code ('es' for Spanish, 'en' for English, None for auto-detect).
        """
        self.language = language
        self.model_size = model_size
        self.model = None

        if FASTER_WHISPER_AVAILABLE:
            print(f"[STT] Loading Faster-Whisper model '{model_size}' (language: '{language}')...")
            self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
            print("[STT] Faster-Whisper model loaded.")
        else:
            print("[STT] Operating in Simulation Mode (Faster-Whisper not installed).")

    def transcribe(self, audio_file_path):
        """
        Transcribe audio file to text.
        """
        if not self.model:
            print(f"[STT Simulation] Transcribing audio file {audio_file_path}")
            return "Hola robot avanza tres pasos hacia adelante y dime la distancia"

        print(f"[STT] Transcribing '{audio_file_path}'...")
        segments, _ = self.model.transcribe(
            audio_file_path, 
            language=self.language, 
            beam_size=5
        )
        text = " ".join([segment.text for segment in segments]).strip()
        print(f"[STT Result]: '{text}'")
        return text

    def record_microphone(self, output_wav_path="input_temp.wav", duration=5, sample_rate=16000):
        """
        Record audio from connected USB / Pi microphone.
        """
        try:
            import pyaudio
            print(f"[STT] Recording microphone for {duration} seconds...")
            chunk = 1024
            format_pcm = pyaudio.paInt16
            channels = 1

            p = pyaudio.PyAudio()
            stream = p.open(format=format_pcm,
                             channels=channels,
                             rate=sample_rate,
                             input=True,
                             frames_per_buffer=chunk)

            frames = []
            for _ in range(0, int(sample_rate / chunk * duration)):
                data = stream.read(chunk, exception_on_overflow=False)
                frames.append(data)

            stream.stop_stream()
            stream.close()
            p.terminate()

            wf = wave.open(output_wav_path, 'wb')
            wf.setnchannels(channels)
            wf.setsampwidth(p.get_sample_size(format_pcm))
            wf.setframerate(sample_rate)
            wf.writeframes(b''.join(frames))
            wf.close()

            print(f"[STT] Saved recording to {output_wav_path}")
            return output_wav_path

        except Exception as e:
            print(f"[STT Error] Microphone recording failed: {e}")
            return None
