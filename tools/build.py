"""Builds index.html (one self-contained file) from src/game.html and assets/photo.jpg."""
import base64, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "src/game.html").read_text()
photo = base64.b64encode((root / "assets/photo.jpg").read_bytes()).decode()
jingle = base64.b64encode((root / "assets/jingle.mp3").read_bytes()).decode()
(root / "index.html").write_text(html.replace("__PHOTO__", photo).replace("__JINGLE__", jingle))
print("wrote index.html")
