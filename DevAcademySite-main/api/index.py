"""Ponto de entrada serverless da DevAcademy na Vercel."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from server import Handler  # noqa: E402


class handler(Handler):
    """Adaptador BaseHTTPRequestHandler para o runtime Python da Vercel."""
