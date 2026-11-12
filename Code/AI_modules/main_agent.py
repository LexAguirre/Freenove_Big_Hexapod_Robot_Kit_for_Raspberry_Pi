#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main AI Robot Agent Orchestrator.
Integrates Speech-to-Text (Faster-Whisper), Ollama Function Calling (Qwen 2.5 3B),
Robot Hardware Actuation, Computer Vision (Hailo-8), and Text-to-Speech (Piper).
"""

import os
import sys
import json
import time

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("[Agent Warning] 'ollama' Python library not installed. Run 'pip install ollama'.")

# Import modular AI subcomponents
from tools import TOOLS, execute_tool
from stt import STTEngine
from tts import TTSEngine
from cv import VisionEngine


class HexapodAIAgent:
    def __init__(self, model_name="qwen2.5:3b", language="es", voice_model="es_MX-ald-medium.onnx"):
        """
        Initialize the Hexapod AI Agent.
        """
        self.model_name = model_name
        self.language = language
        
        print(f"=== Initializing Hexapod AI Agent ({language.upper()}) ===")
        print(f"[Agent] LLM Model: {model_name}")
        
        # Initialize Sub-engines
        self.stt = STTEngine(model_size="base", language=language)
        self.tts = TTSEngine(voice_model=voice_model)
        self.cv = VisionEngine()
        
        # Set System Prompt according to language
        if self.language == "es":
            self.system_prompt = (
                "Eres HexaAI, un asistente robótico hexápodo inteligente y amable. "
                "Responde a las preguntas del usuario de forma breve y concisa en español. "
                "Cuando el usuario pida realizar acciones físicas (como caminar, encender luces, "
                "medir distancia o mover la cabeza), DEBES invocar la herramienta/función adecuada."
            )
        else:
            self.system_prompt = (
                "You are HexaAI, an intelligent and friendly hexapod robot assistant. "
                "Respond to user queries concisely. When asked to perform physical actions "
                "(such as walking, turning on lights, measuring distance, or panning the head), "
                "you MUST call the appropriate tool/function."
            )

    def process_turn(self, user_text):
        """
        Process a single turn of user input text through Ollama LLM + Function Calling.
        """
        print(f"\n[User Input]: '{user_text}'")

        if not OLLAMA_AVAILABLE:
            print("[Agent Simulation] Ollama library missing. Simulating response.")
            response_text = f"Simulado: He recibido tu comando '{user_text}' y ejecuté las acciones necesarias."
            self.tts.speak(response_text, language=self.language)
            return response_text

        # Optionally attach vision environment summary
        vision_info = self.cv.get_environment_summary()
        full_user_prompt = f"{user_text}\n\n[Información Visual Cámara: {vision_info}]"

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": full_user_prompt}
        ]

        try:
            print(f"[Agent] Querying Ollama ({self.model_name}) with tool schema...")
            response = ollama.chat(
                model=self.model_name,
                messages=messages,
                tools=TOOLS
            )

            message = response.get('message', {})
            tool_calls = message.get('tool_calls')

            # Handle Function Calling
            if tool_calls:
                print(f"[Agent] LLM requested {len(tool_calls)} tool execution(s).")
                messages.append(message)

                for tool in tool_calls:
                    fn_name = tool['function']['name']
                    fn_args = tool['function']['arguments']

                    # Execute the physical hardware tool
                    tool_result = execute_tool(fn_name, fn_args)

                    # Append tool result back to LLM conversation
                    messages.append({
                        'role': 'tool',
                        'content': json.dumps({'result': tool_result})
                    })

                # Request final text summary response from LLM after tool execution
                final_response = ollama.chat(model=self.model_name, messages=messages)
                final_text = final_response['message']['content']
            else:
                final_text = message.get('content', '')

            print(f"[HexaAI Answer]: {final_text}")
            
            # Speak response out loud via TTS
            self.tts.speak(final_text, language=self.language)
            return final_text

        except Exception as e:
            error_msg = f"Error en el procesamiento del agente: {e}"
            print(f"[Agent Error] {error_msg}")
            return error_msg

    def listen_and_process(self, duration=5):
        """
        Record voice input from microphone, transcribe with STT, and process turn.
        """
        audio_file = self.stt.record_microphone(duration=duration)
        if audio_file and os.path.exists(audio_file):
            user_text = self.stt.transcribe(audio_file)
            if user_text:
                return self.process_turn(user_text)
            else:
                print("[Agent] No speech recognized.")
        return None


if __name__ == "__main__":
    # Test script in Spanish
    agent = HexapodAIAgent(model_name="qwen2.5:3b", language="es")
    
    # Run a text command turn
    test_command = "Hola HexaAI, mide la distancia del obstáculo y cambia las luces LED a color verde."
    agent.process_turn(test_command)
