"""Make the project importable and stand in for the Gemini SDK if it's missing."""
import importlib
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

try:
    importlib.import_module("google.generativeai")
except ImportError:
    google = sys.modules.setdefault("google", types.ModuleType("google"))
    genai = types.ModuleType("google.generativeai")
    genai.configure = lambda **kwargs: None
    genai.GenerativeModel = lambda *args, **kwargs: None
    google.generativeai = genai
    sys.modules["google.generativeai"] = genai
