"""Build the optional invitation from the main site without needing the guest CSV."""

from pathlib import Path
import re

PUBLIC = Path(__file__).resolve().parent.parent / "public"


def build_special():
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    config = (PUBLIC / "config.js").read_text(encoding="utf-8")
    html = re.sub(r"<!-- gift:start -->.*?<!-- gift:end -->", "", html, flags=re.S)
    config = re.sub(r"// gift:start.*?// gift:end", "", config, flags=re.S)
    html = re.sub(r'(aria-controls="[^"]*)\s+hadiah\b', r"\1", html)
    if "hadiah" in html or "gift-" in html or "bankAccounts" in config:
        raise ValueError("Check the gift markers before publishing the special invitation.")

    # Leave fragment links relative to the current invitation, including its guest query.
    html = re.sub(r'((?:src|href)=")(assets/|styles\.css|app\.js)', r"\1../\2", html)
    # Avoid cached copies of the original script, which required gift controls.
    html = html.replace('src="../app.js"', 'src="../app.js?v=2"')
    target = PUBLIC / "undangan"
    target.mkdir(exist_ok=True)
    (target / "index.html").write_text(html, encoding="utf-8")
    (target / "config.js").write_text(config, encoding="utf-8")


if __name__ == "__main__":
    build_special()
