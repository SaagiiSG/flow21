#!/usr/bin/env python3
"""Push the flow21 logo SVGs in branding/ into the app.

Run from the repo root after changing any branding/*.svg:
    python3 branding/apply.py && bun tauri icon branding/flow21-app-icon-1024.png

Writes the React logo components (same names/props, so no caller changes),
renders the 13 tray PNGs in src-tauri/resources/, and renders the 1024 app icon.
Needs Google Chrome (used headless to rasterise SVG) and macOS `sips`.
"""
import os, re, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "branding")
ICONS = os.path.join(ROOT, "src", "components", "icons")
RES = os.path.join(ROOT, "src-tauri", "resources")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INK, PAPER, AMBER = "#191816", "#f7f5f0", "#d97706"


def read_svg(name):
    s = open(os.path.join(B, name)).read()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    sw = float(re.search(r'stroke-width="([\d.]+)"', s).group(1))
    ds = re.findall(r'<path[^>]*\sd="([^"]+)"', s)
    assert ds, f"no paths in {name}"
    return vb, sw, ds


mark_vb, mark_sw, mark_d = read_svg("flow21-mark.svg")
glyph_vb, glyph_sw, glyph_d = read_svg("flow21-glyph.svg")
assert glyph_vb == "0 0 512 512", "tray art assumes a 512 glyph box"
_, _, mw, mh = map(float, mark_vb.split())

STROKE = 'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'


def paths(ds, c, w, extra=""):
    return f'<g {STROKE.format(c=c, w=w)}{extra}>' + "".join(f'<path d="{d}"/>' for d in ds) + "</g>"


# Small voice wave for the "recording" disc: uneven peaks above and below centre.
def voice_wave(cx, cy, half_w, amps):
    x = cx - half_w * len(amps) / 2
    d, sign = f"M{x:.1f},{cy}", -1
    for a in amps:
        c = a * 4 / 3 * sign
        d += f" C{x + half_w * .33:.1f},{cy + c:.1f} {x + half_w * .67:.1f},{cy + c:.1f} {x + half_w:.1f},{cy}"
        x += half_w
        sign = -sign
    return d


REC = voice_wave(256, 256, 50, [40, 95, 130, 75, 110, 45])
DOTS = [(146, 256), (256, 256), (366, 256)]
BADGE_CUT = '<circle cx="392" cy="392" r="132" fill="black"/>'
BANG = ('<line x1="392" y1="330" x2="392" y2="400" stroke="black" stroke-width="34" stroke-linecap="round"/>'
        '<circle cx="392" cy="452" r="20" fill="black"/>')


def svg512(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">{body}</svg>'


def disc(color, knock):  # filled disc with `knock` (black-on-white mask art) cut out
    return (f'<defs><mask id="k"><rect width="512" height="512" fill="white"/>{knock}</mask></defs>'
            f'<circle cx="256" cy="256" r="244" fill="{color}" mask="url(#k)"/>')


rec_knock = f'<path d="{REC}" {STROKE.format(c="black", w=40)}/>'
dots_knock = "".join(f'<circle cx="{x}" cy="{y}" r="34" fill="black"/>' for x, y in DOTS)
tile = lambda inner: f'<rect x="16" y="16" width="480" height="480" rx="112" fill="{INK}"/>' + inner
glyph_on_tile = f'<g transform="translate(256 256) scale(0.82) translate(-256 -256)">{paths(glyph_d, PAPER, glyph_sw)}</g>'


def with_badge(art, badge_color):
    return (f'<defs><mask id="w"><rect width="512" height="512" fill="white"/>{BADGE_CUT}</mask>'
            f'<mask id="x"><rect width="512" height="512" fill="white"/>{BANG}</mask></defs>'
            f'<g mask="url(#w)">{art}</g><circle cx="392" cy="392" r="108" fill="{badge_color}" mask="url(#x)"/>')


tray = {}
for suffix, c in (("", "#ffffff"), ("_dark", "#000000")):  # "" = light glyph for dark menu bars
    tray[f"tray_idle{suffix}"] = paths(glyph_d, c, glyph_sw)
    tray[f"tray_recording{suffix}"] = disc(c, rec_knock)
    tray[f"tray_transcribing{suffix}"] = disc(c, dots_knock)
    tray[f"tray_idle_warning{suffix}"] = with_badge(paths(glyph_d, c, glyph_sw), c)
tray["handy"] = tile(glyph_on_tile)  # "Colored" tray theme
tray["recording"] = f'<circle cx="256" cy="256" r="244" fill="{INK}"/><path d="{REC}" {STROKE.format(c=PAPER, w=40)}/>'
tray["transcribing"] = f'<circle cx="256" cy="256" r="244" fill="{INK}"/>' + "".join(
    f'<circle cx="{x}" cy="{y}" r="34" fill="{PAPER}"/>' for x, y in DOTS)
tray["handy_warning"] = with_badge(tile(glyph_on_tile), AMBER)


def render(svg_path, png_path, size):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={tempfile.gettempdir()}/flow21-chrome-render",
                    "--default-background-color=00000000", f"--window-size={size},{size}",
                    f"--screenshot={png_path}", f"file://{svg_path}"],
                   check=True, capture_output=True)
    assert os.path.getsize(png_path) > 0, png_path


with tempfile.TemporaryDirectory() as tmp:
    for name, body in tray.items():
        src = os.path.join(tmp, name + ".svg")
        open(src, "w").write(svg512(body))
        big = os.path.join(tmp, name + ".png")
        render(src, big, 512)
        subprocess.run(["sips", "-z", "64", "64", big, "--out", os.path.join(RES, name + ".png")],
                       check=True, capture_output=True)
    render(os.path.join(B, "flow21-app-icon.svg"), os.path.join(B, "flow21-app-icon-1024.png"), 1024)


# --- React components: keep Handy's component names and props so callers stay untouched.
def jsx_paths(ds, indent="      "):
    return "\n".join(f'{indent}<path d="{d}" />' for d in ds)


HEADER = "// Generated by branding/apply.py from branding/*.svg. Edit the SVG, then rerun.\n"
SVG_STROKE = 'fill="none" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round"'

open(os.path.join(ICONS, "HandyTextLogo.tsx"), "w").write(HEADER + f'''const HandyTextLogo = ({{
  width,
  height,
  className,
}}: {{
  width?: number;
  height?: number;
  className?: string;
}}) => (
  <svg
    width={{width}}
    height={{height ?? (width ? (width * {mh:g}) / {mw:g} : undefined)}}
    viewBox="{mark_vb}"
    {SVG_STROKE}
    strokeWidth={{{mark_sw:g}}}
    className={{`text-text ${{className ?? ""}}`}}
    role="img"
    aria-label="flow21"
    xmlns="http://www.w3.org/2000/svg"
  >
{jsx_paths(mark_d, "    ")}
  </svg>
);

export default HandyTextLogo;
''')

# Tight viewBox around the glyph: control points bound each Bezier, plus half the stroke.
_nums = [float(n) for d in glyph_d for n in re.findall(r"-?\d+(?:\.\d+)?", d)]
_xs, _ys = _nums[0::2], _nums[1::2]
_pad = glyph_sw / 2 + 2
glyph_tight_vb = (f"{min(_xs) - _pad:g} {min(_ys) - _pad:g} "
                  f"{max(_xs) - min(_xs) + 2 * _pad:g} {max(_ys) - min(_ys) + 2 * _pad:g}")

# Also used in the recording pill (src/overlay), which passes its own colour class.
open(os.path.join(ICONS, "HandyHand.tsx"), "w").write(HEADER + f'''const HandyHand = ({{
  width,
  height,
  className,
}}: {{
  width?: number | string;
  height?: number | string;
  className?: string;
}}) => (
  <svg
    width={{width || 24}}
    height={{height || 24}}
    viewBox="{glyph_tight_vb}"
    {SVG_STROKE}
    strokeWidth={{{glyph_sw:g}}}
    className={{className ?? "text-text"}}
    xmlns="http://www.w3.org/2000/svg"
  >
{jsx_paths(glyph_d, "    ")}
  </svg>
);

export default HandyHand;
''')

# Mascot slot keeps Handy's 151x165 box so Mascot.tsx's sizing still fits; shows the app tile.
open(os.path.join(ICONS, "HandyMascot.tsx"), "w").write(HEADER + f'''/** The flow21 app tile, in the onboarding mascot's slot. */
const HandyMascot = ({{ className = "" }}: {{ className?: string }}) => (
  <svg
    viewBox="0 0 151 165"
    className={{className}}
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
  >
    <svg x="0" y="7" width="151" height="151" viewBox="0 0 512 512">
      <rect x="16" y="16" width="480" height="480" rx="112" fill="{INK}" />
      <g
        transform="translate(256 256) scale(0.82) translate(-256 -256)"
        fill="none"
        stroke="{PAPER}"
        strokeWidth={{{glyph_sw:g}}}
        strokeLinecap="round"
        strokeLinejoin="round"
      >
{jsx_paths(glyph_d, "        ")}
      </g>
    </svg>
  </svg>
);

export default HandyMascot;
''')

dots_jsx = "\n".join(f'          <circle cx="{x}" cy="{y}" r="34" fill="black" />' for x, y in DOTS)
open(os.path.join(ICONS, "TrayIcon.tsx"), "w").write(HEADER + f'''/** The tray icon, matching src-tauri/resources/tray_*.png; uses currentColor like a macOS template image. */
type TrayIconState = "idle" | "recording" | "transcribing";

const TrayIcon = ({{
  state,
  size,
}}: {{
  state: TrayIconState;
  size: number | string;
}}) => (
  <svg
    width={{size}}
    height={{size}}
    viewBox="0 0 512 512"
    xmlns="http://www.w3.org/2000/svg"
  >
    {{state === "idle" ? (
      <g {SVG_STROKE} strokeWidth={{{glyph_sw:g}}}>
{jsx_paths(glyph_d, "        ")}
      </g>
    ) : (
      <>
        <mask id={{`flow21-tray-${{state}}`}}>
          <rect width="512" height="512" fill="white" />
          {{state === "recording" ? (
            <path
              d="{REC}"
              fill="none"
              stroke="black"
              strokeWidth={{40}}
              strokeLinecap="round"
            />
          ) : (
            <>
{dots_jsx}
            </>
          )}}
        </mask>
        <circle
          cx="256"
          cy="256"
          r="244"
          fill="currentColor"
          mask={{`url(#flow21-tray-${{state}})`}}
        />
      </>
    )}}
  </svg>
);

export default TrayIcon;
''')

print("ok: components, 13 tray PNGs, app icon PNG")
