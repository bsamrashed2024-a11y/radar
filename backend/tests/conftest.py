import os
import sys
from pathlib import Path

# تضمين backend/radar في sys.path
ROOT = Path(__file__).resolve().parents[1] / "radar"
sys.path.insert(0, str(ROOT))
