#!/usr/bin/env python3
"""
Switch Lightning AI Studio to L40S GPU
"""

import os
import sys
from lightning_sdk import Machine, Studio

# Configuration
os.environ["LIGHTNING_USER_ID"] = "b970c49b-8d37-48a2-96fe-ddd37ef0ab50"
os.environ["LIGHTNING_API_KEY"] = "3b4c52e2-f46e-4809-b701-77f3bda5ba11"

print("🎮 Switching Lightning AI Studio to L40S GPU...")
print()

# Connect to Studio
s = Studio(
    name="training-devbox",
    teamspace="financial-llm-training-project",
    user="samarth-sudo"
)

print(f"Current machine: {s.machine}")
print()

if str(s.machine) != "Machine.L40S":
    print("⚡ Switching to L40S GPU...")
    s.switch_machine(Machine.L40S)
    print(f"✅ Switched to: {s.machine}")
else:
    print("✅ Already on L40S")

print()
print("GPU is now available!")
print()
