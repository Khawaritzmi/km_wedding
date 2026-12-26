"""Build the optional invitation from the main site without needing the guest CSV."""

from pathlib import Path
import re

PUBLIC = Path(__file__).resolve().parent.parent / "public"


def merge_attendance(html):
    # Keep the shared form and place the farewell after it in the single scene.
    before, rest = html.split("<!-- wishes:closing -->")
    farewell, rest = rest.split("<!-- attendance:start -->")
    attendance, after = rest.split("<!-- attendance:end -->")
    html = before + attendance + farewell + after
    html = html.replace("<span>Ucapan</span>", "<span>Ucapan &amp; Hadir</span>")
    html = html.replace('class="scene wishes-section"', 'class="scene wishes-section combined"')
    html = html.replace('href="styles.css"', 'href="styles.css?v=combined"')
    return html


def build_special():
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    config = (PUBLIC / "config.js").read_text(encoding="utf-8")
    html = re.sub(r"<!-- full:start -->.*?<!-- full:end -->", "", html, flags=re.S)
    config = re.sub(r"// full:start.*?// full:end", "", config, flags=re.S)
    html = merge_attendance(html)
    html = html.replace("akad dan resepsi", "resepsi")
    html = html.replace("Pilih acara dan jumlah tamu", "Pilih jumlah tamu")
    html = html.replace(
        '<p class="credit reveal">dibuat dengan penuh cinta oleh Khaiz</p>',
        '<p class="credit reveal" lang="ja">カイズより、愛を込めて。</p>',
    )
    for section in ("akad", "galeri", "hadiah", "kehadiran"):
        html = re.sub(r'(aria-controls="[^"]*)\s+' + section + r'\b', r"\1", html)
    config = config.replace("'Resepsi 2'", "'Resepsi'")
    if re.search(r"akad|takalar|galeri|gallery|hadiah|gift-|bankAccounts|full:", html + config, re.I):
        raise ValueError("Check the full-only markers before publishing the special invitation.")

    # Leave fragment links relative to the current invitation, including its guest query.
    html = re.sub(r'((?:src|href)=")(assets/|styles\.css|app\.js)', r"\1../\2", html)
    # Older scripts and settings required the gallery and both events.
    html = html.replace('src="../app.js"', 'src="../app.js?v=3"')
    html = html.replace('src="config.js"', 'src="config.js?v=3"')
    target = PUBLIC / "undangan"
    target.mkdir(exist_ok=True)
    (target / "index.html").write_text(html, encoding="utf-8")
    (target / "config.js").write_text(config, encoding="utf-8")


if __name__ == "__main__":
    build_special()
