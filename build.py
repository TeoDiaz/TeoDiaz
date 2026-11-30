import base64
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "assets"
FONTS = ROOT / "fonts"

FONT_FACES = [
    ("HudDisplay", 500, "hud-display-500.woff2"),
    ("HudDisplay", 800, "hud-display-800.woff2"),
    ("HudMono", 400, "hud-mono.woff2"),
]

ABILITIES = [
    ("SAFE LANDING", "Flags, shadow runs, release gates and a rollback plan"),
    ("SCOUT", "Spots cross-team problems early, routes them to owners"),
    ("SCRIBE", "Writes the direction down: ADRs, designs, runbooks"),
    ("OWNERSHIP AURA", "Takes on risk beyond own code: pre-mortems, audits"),
    ("SUMMONER", "Runs AI agents in parallel and verifies every claim"),
    ("MENTOR", "Mentors engineers; helped a designer ship backend code"),
]

TITLES = {
    "quest-log": "QUEST LOG",
    "achievements": "ACHIEVEMENTS",
    "side-quests": "SIDE QUESTS",
}

TITLE_FONT_SIZE = 26
TITLE_LETTER_SPACING = 5
TITLE_TEXT_X = 60


def uses_font(template, family, weight):
    if family not in template:
        return False
    return weight != 500 or 'font-weight="500"' in template


def font_css(template):
    rules = []
    for family, weight, file in FONT_FACES:
        if not uses_font(template, family, weight):
            continue
        data = base64.b64encode((FONTS / file).read_bytes()).decode()
        rules.append(
            f"@font-face {{ font-family: '{family}'; font-weight: {weight}; "
            f"src: url(data:font/woff2;base64,{data}) format('woff2'); }}"
        )
    return "\n    ".join(rules)


def text_width(text, font_file, size, letter_spacing):
    font = TTFont(FONTS / font_file)
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    units = sum(hmtx[cmap[ord(c)]][0] for c in text)
    return units / font["head"].unitsPerEm * size + letter_spacing * len(text)


def abilities_svg():
    rows = []
    for i, (name, description) in enumerate(ABILITIES):
        y = 140 + i * 64
        delay = f"animation-delay:{i * 2}s"
        rows.append(
            f"""<g>
      <rect class="key-glow" x="500" y="{y}" width="44" height="44" rx="6" fill="#ff2a6d" filter="url(#blur)" style="{delay}"/>
      <rect class="key" x="500" y="{y}" width="44" height="44" rx="6" fill="#1a0b2e" stroke="#05d9e8" stroke-width="1.5" style="{delay}"/>
      <text x="522" y="{y + 29}" text-anchor="middle" class="display" font-weight="800" font-size="20" fill="#d1f7ff">{i + 1}</text>
      <text x="562" y="{y + 18}" class="display" font-weight="500" font-size="17" letter-spacing="2" fill="#05d9e8">{name}</text>
      <text x="562" y="{y + 40}" class="mono" font-size="14" fill="#d1f7ff" fill-opacity=".8">{description}</text>
    </g>"""
        )
    return "\n    ".join(rows)


def render(template, **replacements):
    svg = template.replace("/*FONTS*/", font_css(template))
    for key, value in replacements.items():
        svg = svg.replace(key, str(value))
    return svg


def main():
    OUT.mkdir(exist_ok=True)

    for name in ("hero", "continue"):
        (OUT / f"{name}.svg").write_text(render((SRC / f"{name}.svg").read_text()))

    character = (SRC / "character.svg").read_text()
    (OUT / "character.svg").write_text(render(character, **{"/*ABILITIES*/": abilities_svg()}))

    title = (SRC / "title.svg").read_text()
    for slug, text in TITLES.items():
        width = text_width(text, "hud-display-800.woff2", TITLE_FONT_SIZE, TITLE_LETTER_SPACING)
        line_x = round(TITLE_TEXT_X + width + 18)
        (OUT / f"title-{slug}.svg").write_text(
            render(title, **{"{{TEXT}}": text, "{{LINE_X}}": line_x, "{{RUN}}": 972 - line_x})
        )


if __name__ == "__main__":
    main()
