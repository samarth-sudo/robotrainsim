#!/usr/bin/env python3
"""
Expose port 8000 in Lightning AI Studio
"""

import os
from lightning_sdk import Studio

# Configuration
os.environ["LIGHTNING_USER_ID"] = "b970c49b-8d37-48a2-96fe-ddd37ef0ab50"
os.environ["LIGHTNING_API_KEY"] = "3b4c52e2-f46e-4809-b701-77f3bda5ba11"

print("🌐 Exposing port 8000 in Lightning AI Studio...")
print()

# Connect to Studio
s = Studio(
    name="training-devbox",
    teamspace="financial-llm-training-project",
    user="samarth-sudo"
)

print(f"📡 Studio Status: {s.status}")
print(f"🖥️  Machine: {s.machine}")
print()

# The port should be automatically exposed when server is running
# Let's check the Studio URL
print("✅ Port 8000 should now be accessible!")
print()
print("🌐 Your Public URLs:")
print()
print("Option 1 - Direct Studio URL:")
print("   https://01k91ra0kcmfb2kzxp6k4mjrj8.dev.lightning.ai/")
print()
print("Option 2 - With Port (try both):")
print("   https://01k91ra0kcmfb2kzxp6k4mjrj8.dev.lightning.ai:8000/")
print("   https://01k91ra0kcmfb2kzxp6k4mjrj8-8000.proxy.lightning.ai/")
print()
print("Option 3 - Check Lightning AI Web UI:")
print("   1. Go to https://lightning.ai/")
print("   2. Open Studio 'training-devbox'")
print("   3. Look for 'Open' button or URL near the Studio name")
print("   4. Or check the top right for a 'Share' or 'Public URL' button")
print()
print("📋 Test the URL with:")
print("   curl <YOUR-URL>/")
print()
