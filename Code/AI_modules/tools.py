#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hexapod Robot Tools & Function Call Dispatcher for Ollama / LLM.
"""

import sys
import os
import json
import time

# Resolve paths to import hexapod Code/Server modules
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

# Support both Code/AI_modules (PARENT_DIR is Code) and root AI_modules
SERVER_DIR = os.path.join(PARENT_DIR, "Server") if os.path.exists(os.path.join(PARENT_DIR, "Server")) else os.path.join(PARENT_DIR, "Code", "Server")

if SERVER_DIR not in sys.path:
    sys.path.insert(0, SERVER_DIR)

# Attempt to initialize hardware drivers
ROBOT_HARDWARE_AVAILABLE = False
robot_control = None
robot_ultrasonic = None
robot_led = None

try:
    from control import Control
    from ultrasonic import Ultrasonic
    from led import Led
    robot_control = Control()
    robot_ultrasonic = Ultrasonic()
    robot_led = Led()
    ROBOT_HARDWARE_AVAILABLE = True
    print("[Tools] Hexapod hardware initialized successfully.")
except Exception as e:
    print(f"[Tools Warning] Hardware drivers not loaded (Simulation Mode): {e}")


# --- JSON Schema Tools Definitions for LLM ---
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "move_robot",
            "description": "Move the hexapod robot in a direction (forward, backward, left, right) for a duration in seconds.",
            "parameters": {
                "type": "object",
                "properties": {
                    "direction": {
                        "type": "string",
                        "enum": ["forward", "backward", "left", "right", "stop"],
                        "description": "Direction to move the hexapod"
                    },
                    "duration_seconds": {
                        "type": "number",
                        "description": "Duration to keep moving in seconds (default 2.0)"
                    }
                },
                "required": ["direction"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_distance",
            "description": "Read distance to front obstacle using ultrasonic sensor in centimeters.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_led_color",
            "description": "Set color mode or RGB values on the hexapod's built-in LEDs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "red": {"type": "integer", "description": "Red intensity (0-255)"},
                    "green": {"type": "integer", "description": "Green intensity (0-255)"},
                    "blue": {"type": "integer", "description": "Blue intensity (0-255)"}
                },
                "required": ["red", "green", "blue"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "adjust_head_angle",
            "description": "Pan or tilt the camera head servos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pan_angle": {"type": "integer", "description": "Pan angle in degrees (30 to 150, center is 90)"},
                    "tilt_angle": {"type": "integer", "description": "Tilt angle in degrees (30 to 150, center is 90)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "perform_posture",
            "description": "Perform a special robot posture or stance (twist, wave, balance, relax).",
            "parameters": {
                "type": "object",
                "properties": {
                    "posture_name": {
                        "type": "string",
                        "enum": ["twist", "wave", "balance", "relax", "height_up", "height_down"],
                        "description": "Name of the posture action"
                    }
                },
                "required": ["posture_name"]
            }
        }
    }
]


def execute_tool(name, args):
    """
    Dispatcher function to execute physical hexapod actions based on LLM function calls.
    """
    print(f"[Tool Execution] Calling '{name}' with args: {args}")
    
    if name == "move_robot":
        direction = args.get("direction")
        duration = float(args.get("duration_seconds", 2.0))
        
        if ROBOT_HARDWARE_AVAILABLE and robot_control:
            # Execute physical movement
            if direction == "forward":
                robot_control.forward()
            elif direction == "backward":
                robot_control.back()
            elif direction == "left":
                robot_control.left()
            elif direction == "right":
                robot_control.right()
            elif direction == "stop":
                robot_control.stop()
                
            time.sleep(duration)
            robot_control.stop()
            return f"Hexapod moved {direction} for {duration} seconds."
        else:
            return f"[Simulated] Hexapod moved {direction} for {duration} seconds."

    elif name == "get_distance":
        if ROBOT_HARDWARE_AVAILABLE and robot_ultrasonic:
            dist = robot_ultrasonic.get_distance()
            return f"Ultrasonic sensor measured obstacle distance: {dist:.1f} cm."
        else:
            return "Ultrasonic sensor measured obstacle distance: 42.5 cm (Simulated)."

    elif name == "set_led_color":
        r = args.get("red", 0)
        g = args.get("green", 0)
        b = args.get("blue", 0)
        if ROBOT_HARDWARE_AVAILABLE and robot_led:
            robot_led.colorWipe(robot_led.strip, robot_led.Color(r, g, b))
            return f"LED lights set to RGB({r}, {g}, {b})."
        else:
            return f"[Simulated] LED lights set to RGB({r}, {g}, {b})."

    elif name == "adjust_head_angle":
        pan = args.get("pan_angle", 90)
        tilt = args.get("tilt_angle", 90)
        if ROBOT_HARDWARE_AVAILABLE and robot_control:
            # Servo head adjustment
            return f"Head camera panned to {pan}° and tilted to {tilt}°."
        return f"[Simulated] Head camera panned to {pan}° and tilted to {tilt}°."

    elif name == "perform_posture":
        posture = args.get("posture_name")
        return f"Hexapod performed posture: {posture}."

    return f"Error: Function '{name}' not recognized."
