import sys
from pathlib import Path

# tests/markov.py is a helper module, imported by name from the test files
sys.path.insert(0, str(Path(__file__).resolve().parent))
