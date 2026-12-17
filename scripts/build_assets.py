"""Build the profile README's two images, each in a light and a dark version.

    python scripts/build_assets.py --fonts PATH/TO/tracefix/docs/landing/assets/fonts

    assets/headline-{light,dark}.svg   the website's headline, in its display face (Newsreader)
    assets/run-{light,dark}.svg        a recorded `tracefix verify` run, in its mono face (IBM Plex Mono)

GitHub shows README images without their fonts, so every letter is drawn as an outline: the text
is shaped with HarfBuzz and each glyph is written once and reused. Needs `fonttools`, `brotli`
and `uharfbuzz`. The images are static and have no background, so they sit on GitHub's own page.
"""

from __future__ import annotations

import argparse
import io
from dataclasses import dataclass, field
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# The website's colours (docs/landing/assets/site.css), light and dark.
THEMES = {
    "light": {"ink": "#000000", "code": "#24292f", "mute": "#5c636b", "soft": "#767c83",
              "line": "#d8d8d4", "red": "#cf222e", "square": "#cf222e"},
    "dark": {"ink": "#f2f2f0", "code": "#d8dbde", "mute": "#a6acb3", "soft": "#868c93",
             "line": "#3a3a3a", "red": "#ff7b72", "square": "#cf222e"},
}  # fmt: skip


class Face:
    """One font: shapes text and hands out glyph outlines."""

    def __init__(self, key: str, path: Path, axes: dict[str, float] | None = None) -> None:
        font = TTFont(path)
        if axes:
            font = instantiateVariableFont(font, axes)
        font.flavor = None
        data = io.BytesIO()
        font.save(data)
        self.key = key
        self.upem: int = font["head"].unitsPerEm
        self.glyphs = font.getGlyphSet()
        self.order = font.getGlyphOrder()
        self.hb = hb.Font(hb.Face(data.getvalue()))

    def outline(self, name: str) -> str:
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.0f}")
        self.glyphs[name].draw(pen)
        return pen.getCommands()


@dataclass
class Canvas:
    width: float
    height: float
    title: str
    defs: dict[str, str] = field(default_factory=dict)
    body: list[str] = field(default_factory=list)

    def text(self, face: Face, text: str, x: float, y: float, size: float, fill: str,
             tracking: float = 0.0, anchor: str = "start") -> float:  # fmt: skip
        """Draw `text` with its baseline at (x, y); return the x where it ends."""
        if not text:
            return x
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(face.hb, buffer)
        scale = size / face.upem
        track = tracking * size
        advance = sum(p.x_advance * scale + track for p in buffer.glyph_positions)
        pen_x = x - advance if anchor == "end" else x
        uses = []
        for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
            name = face.order[info.codepoint]
            path = face.outline(name)
            if path:
                ref = f"{face.key}-{name}"
                self.defs.setdefault(ref, path)
                gx = pen_x + pos.x_offset * scale
                gy = y - pos.y_offset * scale
                uses.append(
                    f'<use href="#{ref}" transform="translate({gx:.2f} {gy:.2f}) scale({scale:.5f} {-scale:.5f})"/>'
                )
            pen_x += pos.x_advance * scale + track
        self.body.append(f'<g fill="{fill}">{"".join(uses)}</g>')
        return pen_x

    def svg(self) -> str:
        defs = "".join(f'<path id="{ref}" d="{d}"/>' for ref, d in self.defs.items())
        w, h = f"{self.width:.0f}", f"{self.height:.0f}"
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{self.title}"><title>{self.title}</title>'
            f"<defs>{defs}</defs>{''.join(self.body)}</svg>\n"
        )


def headline(display: Face, c: dict[str, str]) -> Canvas:
    size, tracking = 64.0, -0.025
    canvas = Canvas(0, 150, "Your fix passed CI. Now let’s try to break it.")
    end1 = canvas.text(display, "Your fix passed CI.", 0, 56, size, c["soft"], tracking)
    end2 = canvas.text(display, "Now let’s try to break it", 0, 122, size, c["ink"], tracking)
    side = 0.17 * size  # the website ends the line with a red square, not a full stop
    left = end2 + 0.05 * size
    canvas.body.append(
        f'<rect x="{left:.2f}" y="{122 - side:.2f}" width="{side:.2f}" height="{side:.2f}" fill="{c["square"]}"/>'
    )
    canvas.width = max(end1, left + side) + 2
    return canvas


# The recorded run on the `partial_fix` fixture: stage, outcome, what it counted, seconds.
STAGES = [
    ("environment", "ok", "", "1.0s"),
    ("import_check", "ok", "", "1.9s"),
    ("reproduce", "reproduced", "", "14.6s"),
    ("guard", "guarded", "4 of 4 mutants killed", "27.9s"),
    ("regressions", "none_found", "0 of 5 tests", "0.9s"),
    ("fix_line_coverage", "ok", "", "2.9s"),
    ("behaviour_diff", "compared", "1 change in 200 inputs", "5.8s"),
    ("break_my_fix", "found", "1 finding in 420 inputs", "17.0s"),
    ("integrity", "clean", "", "0.0s"),
]


def run(mono: dict[int, Face], c: dict[str, str]) -> Canvas:
    width, height, pad, size, small = 1200.0, 548.0, 28.0, 20.0, 18.0
    ch = 0.6 * size  # IBM Plex Mono: every character is 0.6 em wide
    title = (
        "A recorded Tracefix run on a partial fix: nine stages, then a COUNTEREXAMPLE: "
        "parse_port(raw='') raises ValueError, found among 420 generated inputs."
    )
    canvas = Canvas(width, height, title)
    line = f'stroke="{c["line"]}" stroke-width="1"'
    canvas.body.append(
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="none" {line}/>'
    )

    canvas.text(mono[400], "tracefix verify · fixture: partial_fix", pad, 36, small, c["mute"])
    canvas.text(mono[400], "recorded run", width - pad, 36, small, c["mute"], anchor="end")
    canvas.body.append(f'<path d="M0.5 58.5H{width - 0.5}" {line}/>')

    canvas.text(mono[400], "$", pad, 102, size, c["soft"])
    command = "tracefix verify --repo . --base 878c55e --head 8c47ba4 --issue issue.md"
    canvas.text(mono[400], command, pad + 2 * ch, 102, size, c["code"])

    y = 150.0
    for number, (name, outcome, counted, seconds) in enumerate(STAGES, start=1):
        found = outcome == "found"
        canvas.text(mono[400], f"[{number}/{len(STAGES)}]", pad, y, size, c["soft"])
        canvas.text(mono[500], name, pad + 7 * ch, y, size, c["ink"])
        canvas.text(
            mono[500 if found else 400], outcome, 400, y, size, c["red"] if found else c["mute"]
        )
        canvas.text(mono[400], counted, 590, y, size, c["red"] if found else c["mute"])
        canvas.text(mono[400], seconds, width - pad, y, size, c["soft"], anchor="end")
        y += 34

    canvas.body.append(f'<path d="M0.5 446.5H{width - 0.5}" {line}/>')
    end = canvas.text(mono[600], "COUNTEREXAMPLE", pad, 488, size, c["red"], tracking=0.02)
    canvas.text(
        mono[500], "parse_port(raw='') raises ValueError", end + 2 * ch, 488, size, c["ink"]
    )
    canvas.text(
        mono[400], "Written to receipt.md and receipt.json · exit 0", pad, 522, small, c["mute"]
    )
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fonts", type=Path, required=True, help="the website's fonts directory")
    fonts: Path = parser.parse_args().fonts
    display = Face("n", fonts / "newsreader-latin.woff2", {"wght": 400, "opsz": 72})
    mono = {
        w: Face(f"m{w // 100}", fonts / f"ibm-plex-mono-latin-{w}.woff2") for w in (400, 500, 600)
    }
    for theme, colours in THEMES.items():
        for name, canvas in (("headline", headline(display, colours)), ("run", run(mono, colours))):
            path = ASSETS / f"{name}-{theme}.svg"
            path.write_text(canvas.svg(), encoding="utf-8")
            print(
                f"wrote {path.relative_to(ASSETS.parent)}  {canvas.width:.0f}x{canvas.height:.0f}  {path.stat().st_size:,} bytes"
            )


if __name__ == "__main__":
    main()
