#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Text-to-Speech (TTS) Module using Piper TTS.
Supports Spanish voices (e.g. es_MX-ald-medium, es_ES-davefx-medium) and English voices.
"""

import os
import subprocess
import shutil

class TTSEngine:
    def __init__(self, voice_model="es_MX-ald-medium.onnx", fallback_engine="espeak-ng"):
        """
        Initialize Piper TTS Engine.
        :param voice_model: Path to the Piper ONNX voice file or model name.
        :param fallback_engine: Fallback TTS if Piper binary is not found.
        """
        self.voice_model = voice_model
        self.fallback_engine = fallback_engine
        self.has_piper = shutil.which("piper") is not None
        
        if self.has_piper:
            print(f"[TTS] Piper engine detected. Using voice model: '{voice_model}'")
        else:
            print(f"[TTS Warning] Piper binary not found in PATH. Will use fallback/echo mode.")

    def speak(self, text, language="es"):
        """
        Synthesize text and play audio out through speaker.
        """
        if not text or not text.strip():
            return

        print(f"[TTS Speaking ({language})]: {text}")

        # Clean text for shell safety
        clean_text = text.replace('"', '\\"').replace("'", "")

        if self.has_piper and os.path.exists(self.voice_model):
            # Piper TTS pipeline: text -> piper -> aplay
            cmd = f'echo "{clean_text}" | piper --model {self.voice_model} --output-raw | aplay -r 22050 -f S16_LE -t raw'
            try:
                subprocess.run(cmd, shell=True, check=True)
                return
            except subprocess.CalledProcessError as e:
                print(f"[TTS Error] Piper playback failed: {e}")

        # Fallback to espeak-ng or terminal simulation
        if shutil.which("espeak-ng"):
            lang_code = "es" if language == "es" else "en"
            cmd = f'espeak-ng -v {lang_code} "{clean_text}"'
            os.system(cmd)
        elif shutil.which("espeak"):
            lang_code = "es" if language == "es" else "en"
            cmd = f'espeak -v {lang_code} "{clean_text}"'
            os.system(cmd)
        else:
            print(f"[TTS Output (Simulated)]: {text}")
