import json
from pathlib import Path

CHURCHES = json.loads(Path(__file__).with_name("churches.json").read_text(encoding="utf-8"))
