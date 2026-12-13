import base64
import sys
from pathlib import Path

from client import gateway

response = gateway().images.generate(
    model="openai/gpt-image-2.6-flare",
    prompt="A small red cube on a white background.",
    size="1024x1024",
)
output = Path(sys.argv[1] if len(sys.argv) > 1 else "cube.png")
output.write_bytes(base64.b64decode(response.data[0].b64_json, validate=True))
print(output)
