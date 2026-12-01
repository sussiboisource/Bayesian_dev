"""Static screen images of the Bayesian Method Optimization card, reproduced on the exact AAP page.

Template = reference/aap-ui/product_details.original.html (the user's SingleFile save). Its <head> (CSS, embedded
Open Sans 400/700, favicon), top navbar is copied unchanged (the footer is left out); sidebar items, cards, fields, info icon and
Back/Proceed buttons reuse the original markup. Only the module title, sidebar labels and card contents change.
Components not on that page (tables, charts) use the app's Bootstrap 5.3.7 until a page showing them is shared.
Writes wireframes-aap/NN-name.html + .png (headless Chrome, 2x for sharp images). Values are illustrative.

Usage: python tools/build_aap_screens.py "<path to chrome.exe>"

made by Akshay Agrawal, intern at DRL :)
"""
SIGNATURE = '<!-- made by Akshay Agrawal, intern at DRL -->'   # hidden in every generated page; keep it on future rebuilds
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = open(os.path.join(ROOT, 'reference', 'aap-ui', 'product_details.original.html'), encoding='utf-8').read()
OUT = os.path.join(ROOT, 'wireframes-aap')

# ---- pieces copied from the original page
HEAD = ORIG[:ORIG.index('<div id=root>')]
HEAD = re.sub(r'<meta http-equiv=content-security-policy[^>]*>', '', HEAD)          # save-time CSP blocks the CDN below
HEAD = HEAD + '<link rel=stylesheet href=https://cdn.jsdelivr.net/npm/bootstrap@5.3.7/dist/css/bootstrap.min.css>'   # after the saved subset, so Bootstrap's own rule order (.row>* before .col-*) holds
BODY = ORIG[ORIG.index('<div id=root>'):]
NAV = BODY[BODY.index('<nav class="navbar'):BODY.index('</nav>') + 6].replace('Intelligent Analytical Experimentation', 'Bayesian Method Optimization')
_b = BODY[BODY.index('<div class="d-flex justify-content-between align-items-center my-2">'):]
BACK = _b[_b.index('<button type=button class="click-btn btn-style5">'):_b.index('</button>') + 9]
_p = _b[_b.index('<button type=button class="click-btn btn-style5 ms-3 disabled" disabled>'):]
PROCEED = _p[:_p.index('</button>') + 9].replace(' disabled" disabled>', '">')
INFO = BODY[BODY.index('<span role=button class=ms-1 data-bs-toggle=tooltip'):]
INFO = INFO[:INFO.index('</span>') + 7]
ARROW_R = PROCEED[PROCEED.index('<svg'):PROCEED.index('</svg>') + 6]

STEPS = ['Product Details', 'Inputs &amp; Outputs', 'Safe Limits', 'Starting Design', 'Results', 'Model &amp; Next Runs', 'Narrow &amp; Finish']
EXTRA_CSS = '''<style>
.tbl th{font-weight:700!important;font-size:13px;color:#495057;background:#f8f9fa}.tbl td{font-size:13px}
.chip{display:inline-block;padding:1px 10px;border-radius:5em;font-size:12px;font-weight:700}
.chip-ok{background:var(--color-4);color:var(--color-5)}.chip-bad{background:var(--color-6);color:var(--color-7)}
.chip-p{background:#ece9ff;color:#4c48f7}.chip-w{background:#fff4d6;color:#8a6200}
.chip-on{background:#4c48f7;color:#fff}.chip-off{background:#fff;color:#6c757d;border:1px dashed #adb5bd}
.why{background:rgb(225,227,255);border-radius:.5rem;padding:.55rem .8rem;font-size:13px}
.stat{background:#f6f5ff;border-radius:1rem;padding:.8rem 1rem}.stat .v{font-size:1.6rem;font-weight:700;color:#3a0085;line-height:1.2}
</style>'''


def sidebar(cur, reached=None):
    """Steps unlock one at a time: done and current steps at full opacity, future (locked) steps at 0.5.
    reached: furthest step already visited, when the loop has come back to an earlier step."""
    items = []
    for i, s in enumerate(STEPS):
        on, locked = i == cur, i > (cur if reached is None else reached)
        items.append(f'<li class=mx-2><div class="btn border-0 text-start rounded-5 w-100 p-2{" bg-white" if on else ""}" style=cursor:{"not-allowed" if locked else "pointer"}>'
                     f'<div class="d-flex mx-2 fs-12 open-sans-600 {"text-dark" if on else "text-white"}" style=opacity:{".5" if locked else "1"}><div class=mx-2>{s}</div></div></div>')
    return '<div class="col-lg-2 bg-drl-color-6 py-4 my-5 overflow-auto position-fixed vh-100"><ul class="list-unstyled mb-0">' + ''.join(items) + '</ul></div>'


def card(title, body, mandatory=False):
    note = '<div class="text-danger open-sans-600 mt-2 fs-12"><em> Fields marked with an asterisk (*) are mandatory.</em></div>' if mandatory else ''
    return (f'<div class="card border-0 rounded-4 p-3 my-3"><div class="d-flex justify-content-between"><div class="sub-header-text open-sans-600 d-flex">{title}{INFO}</div></div>'
            f'<div class="row collapse show">{body}</div>{note}</div>')


def full(*cards):
    return '<div class=row><div class=col-md-12>' + ''.join(cards) + '</div></div>'


def split(left, right, lw=7):
    return f'<div class=row><div class=col-lg-{lw}>{left}</div><div class=col-lg-{12 - lw}>{right}</div></div>'


def dd(label, value='Select...', req=True, cols='col-xl-3 col-lg-4 col-md-4 col-sm-6'):
    star = ' <span class=text-danger>*</span>' if req else ''
    return (f'<div class="{cols} my-1"><div class=dropdown-wrapper style=pointer-events:auto;opacity:1><label class="lable-class open-sans-500 text-muted">{label}{star}</label>'
            f'<div class="pe-4 dropdown-box form-select position-relative" style=cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:flex;align-items:center>{value}</div></div></div>')


def tx(label, value='', placeholder='', req=False, cols='col-xl-3 col-lg-4 col-md-4 col-sm-6'):
    star = '<span class=text-danger> *</span>' if req else ''
    return (f'<div class="{cols} my-1"><div><label class="fs-12 open-sans open-sans-600 mb-1 text-muted">{label}{star}</label>'
            f'<input class="form-control fs-13" placeholder="{placeholder}" type=text value="{value}"></div></div>')


def btn(label, arrow=False, cls=''):
    return f'<button type=button class="click-btn btn-style5 {cls}">{label}{(" " + ARROW_R) if arrow else ""}</button>'


def table(head, rows):
    return ('<div class="col-12 my-1"><div class=table-responsive><table class="table table-bordered align-middle mb-0 tbl"><thead><tr>' +
            ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>' +
            ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div></div>')


def footer_buttons(proceed='Proceed', extra='', disabled=False):
    p = PROCEED.replace('>Proceed ', f'>{proceed} ', 1)
    if disabled:
        p = p.replace('ms-3">', 'ms-3 disabled" disabled>', 1)
    return (f'<div class="d-flex justify-content-between align-items-center my-2"><div>{BACK}</div>'
            f'<div class=d-flex>{extra}{p}</div></div>')


def chip(text, kind):
    return f'<span class="chip chip-{kind}">{text}</span>'


def run_map(dots, w=560, h=250, heat=None, zones=None):
    """pH 2.5-7.5 across, temperature 25-45 °C up; blocked zone = pH > 4.2 and temperature > 40 °C.
    zones: optional [(pH above, temp above, label)] drawn instead, each labelled at its bottom-left corner.
    heat: True, or (shift across, shift up/down, opacity factor) in viewBox units to show another column's map."""
    X = lambda ph: 40 + (ph - 2.5) / 5 * (w - 60)
    Y = lambda t: 10 + (45 - t) / 20 * (h - 50)
    parts = [f'<svg viewBox="0 0 {w} {h}" width=100% xmlns=http://www.w3.org/2000/svg style="font-family:Open Sans,sans-serif">',
             f'<rect x=40 y=10 width={w - 60} height={h - 50} rx=8 fill=#fbfbff stroke=#dcdaf5 />']
    if heat:
        hx, hy, hk = (0, 0, 1) if heat is True else heat
        n = 30
        cw, ch = (w - 60) / n, (h - 50) / n
        for r in range(n):
            for c in range(n):
                x, y = (c + .5) / n, 1 - (r + .5) / n
                v = math.exp(-((x - 0.22) ** 2 / 0.03 + (y - 0.40) ** 2 / 0.06))
                cx_, cy_ = 40 + c * cw + hx, 10 + r * ch + hy
                if v > 0.04 and 40 <= cx_ and cx_ + cw <= w - 20 + 0.5 and 10 <= cy_ and cy_ + ch <= h - 40 + 0.5:   # keep cells inside the plot
                    parts.append(f'<rect x={40 + c * cw + hx:.1f} y={10 + r * ch + hy:.1f} width={cw + .3:.1f} height={ch + .3:.1f} fill=#4c48f7 fill-opacity={0.9 * v * hk:.2f} />')
    bx, by = X(4.2), Y(45)
    parts.append('<defs><pattern id=hatch width=8 height=8 patternUnits=userSpaceOnUse patternTransform="rotate(45)"><rect width=4 height=8 fill="rgba(235,71,71,.22)"/></pattern></defs>')
    if zones is None:
        parts += [f'<rect x={bx:.1f} y={by:.1f} width={w - 20 - bx:.1f} height={Y(40) - by:.1f} fill=url(#hatch) stroke="rgba(235,71,71,1)" stroke-dasharray=4,3 />',
                  f'<text x={w - 26} y={by + 16:.1f} text-anchor=end font-size=11 fill="rgba(235,71,71,1)" font-weight=700>blocked</text>']
    for ph_lo, t_lo, label in zones or []:
        zx = X(ph_lo)
        parts += [f'<rect x={zx:.1f} y={by:.1f} width={w - 20 - zx:.1f} height={Y(t_lo) - by:.1f} fill=url(#hatch) stroke="rgba(235,71,71,1)" stroke-dasharray=4,3 />',
                  f'<text x={zx + 6:.1f} y={Y(t_lo) - 7:.1f} font-size=11 fill="rgba(235,71,71,1)" font-weight=700>{label}</text>']
    for n_, ph, t, kind in dots:
        fill, stroke, col = {'run': ('#4c48f7', '#4c48f7', '#fff'), 'best': ('rgba(48,171,48,1)', 'rgba(48,171,48,1)', '#fff'),
                             'next': ('#fff', '#6900ef', '#6900ef'), 'old': ('#adb5bd', '#adb5bd', '#fff')}[kind]
        dash = ' stroke-dasharray=3,2' if kind == 'next' else ''
        parts.append(f'<circle cx={X(ph):.1f} cy={Y(t):.1f} r=11 fill="{fill}" stroke="{stroke}" stroke-width=2{dash} />'
                     f'<text x={X(ph):.1f} y={Y(t) + 4:.1f} text-anchor=middle font-size=11 font-weight=700 fill="{col}">{n_}</text>')
    parts += [f'<text x=40 y={h - 22} font-size=11 fill=#6c757d>pH 2.5</text><text x={w - 20} y={h - 22} text-anchor=end font-size=11 fill=#6c757d>pH 7.5</text>',
              f'<text x=34 y=20 text-anchor=end font-size=11 fill=#6c757d>45 °C</text><text x=34 y={h - 42} text-anchor=end font-size=11 fill=#6c757d>25 °C</text>',
              f'<text x={(w + 20) / 2} y={h - 6} text-anchor=middle font-size=11 fill=#6c757d>pH (across) · Column temperature (up)</text></svg>']
    return ''.join(parts)


def filebox(name=None):
    """File field: the real empty input, or the same box showing the chosen file."""
    if not name:
        return '<input class="form-control fs-13" type=file>'
    return ('<div class="form-control fs-13 d-flex p-0 overflow-hidden"><span style="background:#f8f9fa;border-right:1px solid #dee2e6;padding:.375rem .75rem">Choose File</span>'
            f'<span style="padding:.375rem .75rem">{name}</span></div>')


def rounds(cur, progress):
    """Round strip on the loop screens (Results <-> Model & Next Runs): done, current and coming rounds + run count."""
    names = ['Round 0 · Starting runs', 'Round 1 · Model runs']
    return ('<div class="d-flex align-items-center mt-1" style=gap:8px>' +
            ''.join(chip(n, 'p' if i < cur else 'on' if i == cur else 'off') for i, n in enumerate(names)) +
            f'<span class="ms-auto fs-13 text-muted">{progress}</span></div>')


def page_plain(content):
    """A page before the steps start (no sidebar): the list of experiments."""
    return (HEAD + EXTRA_CSS + '\n<body>\n' + SIGNATURE + '<div id=root><div data-rht-toaster style=position:fixed;z-index:9999;inset:16px;pointer-events:none></div>' + NAV +
            '<div class="p-4 pb-5" style=background:rgb(225,227,255);position:absolute;top:56px;left:0px;right:0px;bottom:0px;overflow-y:auto>' + content + '</div></div>\n')


def page(cur, content, reached=None):
    return (HEAD + EXTRA_CSS + '\n<body>\n' + SIGNATURE + '<div id=root><div data-rht-toaster style=position:fixed;z-index:9999;inset:16px;pointer-events:none></div>' + NAV +
            '<div class="row g-0">' + sidebar(cur, reached) +
            '<div class="col-lg-10 offset-lg-2 p-4 pb-5" style=background:rgb(225,227,255);position:absolute;top:56px;right:0px;bottom:0px;overflow-y:auto>' +
            content + '</div></div></div>\n')   # AAP footer (support email, Powered by DPEx) left out on purpose


SCREENS = []

# 1 Product Details: same card and fields as the AAP page, filled in
SCREENS.append(('01-product-details', 1080, page(0, full(card('Product Details',
    dd('Vertical', 'API') + dd('Product', 'Product A') + dd('Stage', 'Optimization') + dd('Market', 'India') +
    dd('Test Name', 'Related Substances') + dd('Instrumentation', 'HPLC') +
    tx('Strength', placeholder='Enter Strength') +
    tx('Goal', 'Separate API from Impurity A with Rs ≥ 2.0 in the shortest run', 'Enter Goal', True, 'col-xl-3 col-lg-8 col-md-8 col-sm-6'),
    mandatory=True)) + footer_buttons())))

# 2 Inputs & Outputs
cont = [('pH', '2.5', '7.5', '—'), ('Column temperature', '25', '45', '°C'), ('Gradient time', '10', '30', 'min')]
inputs_body = ('<div class="col-12 fs-13 open-sans-600 text-muted mt-1">Continuous</div>' +
               ''.join(tx('Name', a, req=True) + tx('Lower', b, req=True) + tx('Upper', c, req=True) + tx('Units', d) for a, b, c, d in cont) +
               '<div class="col-12 fs-13 open-sans-600 text-muted mt-3">Categorical</div>' +
               tx('Name', 'Column', req=True) + tx('Options (comma-separated)', 'C18, Phenyl-hexyl, Polar-embedded', req=True, cols='col-xl-9 col-lg-8 col-md-8 col-sm-6') +
               '<div class="col-12 mt-2"><div class=why><b class=text-purple>Starting design:</b> all inputs continuous → Latin hypercube; any categorical input, or any blocked combination (Safe Limits) → Fast Flexible Filling.</div></div>')
outs = [('Critical pair resolution', 'Maximize', '2.0', '', '—'), ('Run time', 'Minimize', '', '', 'min'),
        ('Tailing factor', 'Must-pass', '', '2.0', '—'), ('Back pressure', 'Must-pass', '', '400', 'bar')]
outputs_body = ''.join(dd('CPA', a, cols='col-xl-3 col-lg-4 col-md-4 col-sm-6') + dd('Goal', b, cols='col-xl-3 col-lg-4 col-md-4 col-sm-6') +
                       tx('Lower', c, cols='col-xl-2 col-lg-4 col-md-4 col-sm-6') + tx('Upper', d, cols='col-xl-2 col-lg-4 col-md-4 col-sm-6') +
                       tx('Units', e, cols='col-xl-2 col-lg-4 col-md-4 col-sm-6') for a, b, c, d, e in outs)
SCREENS.append(('02-inputs-outputs', 1330, page(1,
    '<div class="d-flex justify-content-end mt-1">' + btn('Export Excel') + btn('Upload Excel', cls='ms-3') + '</div>' +
    full(card('Critical Procedure Parameters (Inputs)', inputs_body, mandatory=True),
         card('Critical Procedure Attributes (Outputs)', outputs_body + '<div class="col-12 mt-2 fs-12 text-muted">Maximize / Minimize = make as high or as low as possible · Target = get as close as possible to a value · Must-pass = a run fails if it is outside the limit.</div>')) +
    footer_buttons())))

# 3 Safe Limits
C4 = 'col-xl-4 col-lg-4 col-md-4 col-sm-6'
REASON = dd('Reason', 'Column limit', cols=C4)   # every rule says why it can never be run (column, instrument, chemistry)
rules = dd('Input', 'pH', cols=C4) + dd('Condition', 'is above', cols=C4) + tx('Value', '4.2', req=True, cols=C4) + dd('Input', 'Column temperature', cols=C4) + dd('Condition', 'is above', cols=C4) + tx('Value', '40', req=True, cols=C4) + REASON
# rule 2 uses the categorical input: condition "is", value picked from the column options
rule2 = dd('Input', 'Column', cols=C4) + dd('Condition', 'is', cols=C4) + dd('Value', 'C18', cols=C4) + dd('Input', 'pH', cols=C4) + dd('Condition', 'is above', cols=C4) + tx('Value', '6.5', req=True, cols=C4) + REASON
def safe_limits(col='C18'):
    """The Search Area shows one column at a time; Rule 2 (C18 only) disappears for the other columns."""
    zones = [(4.2, 40, 'Rule 1')] + ([(6.5, 25, 'Rule 2 · C18')] if col == 'C18' else [])
    note = ('Showing C18. Rule 1 applies to every column; Rule 2 only to C18, so Phenyl-hexyl and Polar-embedded show Rule 1 only.' if col == 'C18'
            else f'Showing {col}. Only Rule 1 applies here; Rule 2 blocks pH above 6.5 for C18 only.')
    return page(2, split(
        card('Blocked Combinations', '<div class="col-12 fs-13 text-muted mb-1">Settings that must never be run together. Rule 1 (both must be true):</div>' + rules +
             '<div class="col-12 fs-13 text-muted mt-3 mb-1">Rule 2 (both must be true):</div>' + rule2 +
             '<div class="col-12 mt-2">' + btn('Add Rule') + '</div>' +
             '<div class="col-12 mt-3"><div class=why><b class=text-purple>Effect on the starting design:</b> because combinations are blocked, Fast Flexible Filling will be used. It places runs only inside the allowed region of each column; a Latin hypercube slices the full ranges and could put a run in a blocked zone.</div></div>'),
        card('Search Area', dd('Column', col, req=False, cols='col-xl-4 col-md-6') +
             '<div class="col-12 mt-2">' + run_map([], zones=zones) + f'<div class="fs-12 text-muted">{note}</div></div>'), 7) +
        footer_buttons())


SCREENS.append(('03-safe-limits', 1080, safe_limits()))
VARIANTS = [('03-safe-limits--' + c.lower(), 1080, safe_limits(c)) for c in ('Phenyl-hexyl', 'Polar-embedded')]   # for the click-through viewer only

RULES_C18 = [(4.2, 40, 'Rule 1'), (6.5, 25, 'Rule 2 · C18')]   # zones drawn wherever C18 runs can appear

# 4 Starting Design
C3 = 'col-xl-4 col-lg-6 col-md-6'
PLAN = tx('Run Budget (total runs)', '8', req=True, cols=C3) + dd('Runs per Round', '3', cols=C3)   # the plan is set before the first run
HELP_BTN = '<div class="d-flex justify-content-end mt-1">' + btn('Help') + '</div>'


HELP_COL = {'C': '#4c48f7', 'P': '#0F6E56', 'E': '#993556'}   # C18 / Phenyl-hexyl / Polar-embedded


def help_svg(fff):
    """LHS = the 'sudoku' view: 5 runs seen from each pair of inputs, one run in every row and every column slice.
    FFF = candidates in the allowed area grouped into 5 clusters, one run at each centre, columns shared 2 / 2 / 1."""
    svg = '<svg viewBox="0 0 430 225" width=100% xmlns=http://www.w3.org/2000/svg style="font-family:Open Sans,sans-serif">'
    dot = lambda x, y, n, c='#4c48f7': (f'<circle cx={x:.1f} cy={y:.1f} r=9 fill="{c}"/>'
                                        f'<text x={x:.1f} y={y + 4:.1f} text-anchor=middle font-size=10 font-weight=700 fill=#fff>{n}</text>')
    if not fff:
        ph, te, tg = (3, 4, 5, 6, 7), (27, 31, 35, 39, 43), (12, 16, 20, 24, 28)
        p, q, r = (2, 4, 0, 3, 1), (4, 1, 2, 0, 3), range(5)   # run i: pH slice i, temperature slice p[i], gradient slice q[i]
        out = [svg]
        for x0, title, xs, ys, lo, hi in ((5, 'pH × temperature', r, p, 'pH 3', '7'), (150, 'pH × gradient', r, q, 'pH 3', '7'),
                                          (295, 'temperature × gradient', p, q, '27', '43 °C')):
            out.append(f'<text x={x0 + 65} y=12 text-anchor=middle font-size=11 font-weight=700 fill=#495057>{title}</text>')
            out += [f'<rect x={x0 + 26 * i} y={22 + 26 * j} width=26 height=26 fill=#fbfbff stroke=#dcdaf5 />' for i in range(5) for j in range(5)]
            out += [dot(x0 + 26 * xs[k] + 13, 22 + 26 * (4 - ys[k]) + 13, k + 1) for k in range(5)]
            out.append(f'<text x={x0} y=165 font-size=10 fill=#6c757d>{lo}</text><text x={x0 + 130} y=165 text-anchor=end font-size=10 fill=#6c757d>{hi}</text>')
        out.append('<text x=215 y=190 text-anchor=middle font-size=11 fill=#495057>Like a sudoku: every row and every column has exactly one run.</text>'
                   '<text x=215 y=208 text-anchor=middle font-size=10 fill=#6c757d>Runs: 1 = pH 3, 35 °C, 28 min · 2 = pH 4, 43 °C, 16 min · 3 = pH 5, 27 °C, 20 min …</text></svg>')
        return ''.join(out)
    X = lambda v: 10 + (v - 2.5) / 5 * 270
    Y = lambda t: 10 + (45 - t) / 20 * 170
    runs = [(3.2, 41, 'C'), (6.4, 29, 'P'), (4.6, 35, 'E'), (3.6, 28, 'P'), (5.9, 37, 'C')]
    out = [svg, '<defs><pattern id=hh width=7 height=7 patternUnits=userSpaceOnUse patternTransform="rotate(45)"><rect width=3 height=7 fill="rgba(235,71,71,.35)"/></pattern></defs>',
           f'<rect x=10 y=10 width=270 height=170 fill=#fbfbff stroke=#dcdaf5 />']
    seed = 7
    for _ in range(650):   # fixed random candidates, coloured by the nearest run = its cluster
        seed = seed * 16807 % 2147483647; a = seed / 2147483647
        seed = seed * 16807 % 2147483647; b = seed / 2147483647
        v, t = 2.5 + 5 * a, 25 + 20 * b
        if v > 4.2 and t > 40:
            continue
        near = min(runs, key=lambda r: ((v - r[0]) / 5) ** 2 + ((t - r[1]) / 20) ** 2)
        out.append(f'<circle cx={X(v):.1f} cy={Y(t):.1f} r=1.4 fill="{HELP_COL[near[2]]}" fill-opacity=.35 />')
    out.append(f'<rect x={X(4.2):.1f} y={Y(45):.1f} width={X(7.5) - X(4.2):.1f} height={Y(40) - Y(45):.1f} fill=url(#hh) stroke="rgba(235,71,71,1)" />'
               f'<rect x={X(6.5):.1f} y={Y(40):.1f} width={X(7.5) - X(6.5):.1f} height={Y(25) - Y(40):.1f} fill=none stroke="rgba(235,71,71,1)" stroke-dasharray=4,3 />')
    out += [dot(X(v), Y(t), i + 1, HELP_COL[c]) for i, (v, t, c) in enumerate(runs)]
    leg = lambda y, c, s: f'<circle cx=297 cy={y - 4} r=5 fill="{c}"/><text x=307 y={y} font-size=10 fill=#495057>{s}</text>'
    out += [leg(22, HELP_COL['C'], 'C18 (runs 1, 5)'), leg(40, HELP_COL['P'], 'Phenyl-hexyl (2, 4)'), leg(58, HELP_COL['E'], 'Polar-embedded (3)'),
            '<rect x=291 y=70 width=12 height=9 fill=url(#hh) stroke="rgba(235,71,71,1)" /><text x=307 y=78 font-size=10 fill=#495057>pH &gt; 4.2 and &gt; 40 °C</text>',
            '<rect x=291 y=88 width=12 height=9 fill=none stroke="rgba(235,71,71,1)" stroke-dasharray=3,2 /><text x=307 y=96 font-size=10 fill=#495057>C18 only: pH &gt; 6.5</text>',
            '<text x=291 y=122 font-size=10 fill=#6c757d>Small dots = candidates in</text><text x=291 y=136 font-size=10 fill=#6c757d>the allowed area, coloured</text>'
            '<text x=291 y=150 font-size=10 fill=#6c757d>by cluster. Big dot = one</text><text x=291 y=164 font-size=10 fill=#6c757d>run at each cluster centre.</text>',
            '<text x=10 y=196 font-size=10 fill=#6c757d>pH 2.5</text><text x=280 y=196 text-anchor=end font-size=10 fill=#6c757d>pH 7.5</text>'
            '<text x=145 y=214 text-anchor=middle font-size=11 fill=#495057>pH (across) · Column temperature (up)</text></svg>']
    return ''.join(out)


def with_help(html):
    """The Help button's panel: the basic difference between the two starting designs, over the page."""
    side = lambda title, svg, lines: (f'<div class="col-6"><div class="open-sans-600 fs-13 mb-1">{title}</div>{svg}'
                                      '<ul class="fs-13 ps-3 mb-0 mt-1">' + ''.join(f'<li>{x}</li>' for x in lines) + '</ul></div>')
    panel = ('<div style="position:fixed;inset:0;z-index:2000;background:rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center">'
             '<div class="card border-0 rounded-4 p-4" style=width:1000px>'
             '<div class="sub-header-text open-sans-600">Help · Starting Design</div>'
             '<div class="fs-13 text-muted mb-2">Both designs spread the first runs evenly, so the model sees your whole search area before it suggests anything. They differ in what they can handle.</div>'
             '<div class=row>' +
             side('Latin hypercube (LHS)', help_svg(False), ['Cuts each input range into 5 equal slices; each slice is tested exactly once.',
                                                              'Works on a plain rectangle: continuous inputs only, nothing blocked.']) +
             side('Fast Flexible Filling (FFF)', help_svg(True), ['Fills only the allowed area: 5 equal clusters, one run at each centre.',
                                                                    'Shares the columns out (2 / 2 / 1) and never puts a run in a blocked zone.']) +
             '</div><div class="row mt-2">' +
             table(['', 'Latin hypercube', 'Fast Flexible Filling'], [
                 ['<b>Used when</b>', 'All inputs continuous and no blocked combinations', 'Any categorical input (Column) or any blocked combination'],
                 ['<b>Blocked combinations</b>', 'Could place a run inside a blocked zone', 'Never places a run inside a blocked zone'],
                 ['<b>Column input</b>', 'Not handled', 'Columns shared out across the runs']]) +
             '<div class="col-12 mt-2"><div class=why><b class=text-purple>In this experiment:</b> Column is categorical and 2 combinations are blocked, so the tool uses Fast Flexible Filling. '
             'You don\'t have to choose: the tool picks by this rule.</div></div></div>'
             '<div class="d-flex justify-content-end mt-3">' + btn('Close') + '</div></div></div>')
    return html.rstrip('\n') + panel + '\n'


runs = [('1', 3.4, 30, 15, 'C18'), ('2', 4.1, 29, 24, 'Phenyl-hexyl'), ('3', 3.3, 40, 25, 'Polar-embedded'), ('4', 3.9, 38, 14, 'C18'), ('5', 3.75, 34, 20, 'Phenyl-hexyl')]
design_body = (dd('Starting Design', 'Fast Flexible Filling', req=False, cols='col-xl-4 col-lg-6 col-md-6') + dd('No. of Starting Runs', '5', cols='col-xl-4 col-lg-6 col-md-6') +
               dd('Start from Earlier Runs', 'No', req=False, cols='col-xl-4 col-lg-6 col-md-6') + PLAN +
               '<div class="col-12 mt-2"><div class=why><b class=text-purple>Why Fast Flexible Filling:</b> Column is a categorical input and 2 combinations are blocked. FFF places runs at the centres of evenly spread clusters, only inside the allowed region, and shares the columns across the runs. (All continuous and nothing blocked would give a centred maximin Latin hypercube.)</div></div>')
SCREENS.append(('04-starting-design', 1180, page(3, HELP_BTN +
    full(card('Starting Design', design_body)) +
    split(card('Starting Runs', table(['Exp No', 'pH', 'Column temperature (°C)', 'Gradient time (min)', 'Column', 'Check'],
                                      [[a, b, c, d, e, chip('allowed', 'ok')] for a, b, c, d, e in runs])),
          card('Run Map', '<div class="col-12 mt-2">' + run_map([(a, b, c, 'run') for a, b, c, d, e in runs], zones=RULES_C18) + '</div>'), 7) +
    footer_buttons('Send to Empower', btn('Download Excel', cls='me-0')))))

# 4b Starting Design when earlier results are imported: check them, map the coverage, top up only in the gaps
old = [('E1', '3.0', '28', '18', 'C18', '1.5', chip('used', 'ok'), 'Inside the ranges, same method'),
       ('E2', '4.6', '36', '20', 'Phenyl-hexyl', '1.9', chip('used', 'ok'), 'Inside the ranges, same method'),
       ('E3', '6.8', '30', '15', 'C18', '1.1', chip('not used', 'bad'), 'Blocked: C18 with pH above 6.5 (Rule 2)'),
       ('E4', '3.5', '50', '22', 'Polar-embedded', '1.4', chip('not used', 'bad'), 'Outside the temperature range (25–45 °C)')]
topup = [('1', 5.5, 30, 12, 'Polar-embedded'), ('2', 3.2, 41, 26, 'C18'), ('3', 6.0, 26, 24, 'Phenyl-hexyl')]
earlier_design = (dd('Starting Design', 'Fast Flexible Filling', req=False, cols='col-xl-4 col-lg-6 col-md-6') + dd('No. of Starting Runs', '5', cols='col-xl-4 col-lg-6 col-md-6') +
                  dd('Start from Earlier Runs', 'Yes', req=False, cols='col-xl-4 col-lg-6 col-md-6') + PLAN +
                  '<div class="col-12 mt-2"><div class=why><b class=text-purple>Using earlier results:</b> 4 earlier runs imported and checked; 2 can be used. 5 starting runs wanted − 2 usable earlier runs = 3 top-up runs, placed by Fast Flexible Filling in the gaps the earlier runs left, only inside the allowed region.</div></div>')
earlier_upload = ('<div class="col-xl-6 col-lg-8 my-1"><label class="fs-12 open-sans open-sans-600 mb-1 text-muted">Earlier Results (Empower export or Excel)<span class=text-danger> *</span></label>'
                  '' + filebox('earlier_runs_2026-10.xlsx') + '</div><div class="col-xl-6 col-lg-4 my-1 d-flex align-items-end fs-13 text-muted">4 runs read · 2 can be used</div>')
VARIANTS.append(('04-starting-design--earlier', 1430, page(3, HELP_BTN +
    full(card('Starting Design', earlier_design),
         card('Earlier Results', earlier_upload + table(['Exp', 'pH', 'Temp (°C)', 'Gradient (min)', 'Column', 'Resolution', 'Use', 'Reason'], [list(r) for r in old]))) +
    split(card('Top-up Runs', table(['Exp No', 'pH', 'Column temperature (°C)', 'Gradient time (min)', 'Column', 'Check'],
                                    [[a, b, c, d, e, chip('allowed', 'ok')] for a, b, c, d, e in topup])),
          card('Coverage Map', '<div class="col-12 mt-2">' + run_map([('E1', 3.0, 28, 'old'), ('E2', 4.6, 36, 'old')] + [(a, b, c, 'run') for a, b, c, d, e in topup], zones=RULES_C18) +
               '<div class="fs-12 text-muted">Grey = usable earlier runs · purple = top-up runs placed in the gaps</div></div>'), 7) +
    footer_buttons('Send to Empower', btn('Download Excel', cls='me-0')))))

# Help open on step 4 (new experiment and earlier-results branch)
VARIANTS.append(('04-starting-design--help', 1180, with_help(SCREENS[-1][2])))
VARIANTS.append(('04-starting-design--earlier-help', 1430, with_help(next(v[2] for v in VARIANTS if v[0] == '04-starting-design--earlier'))))

# 5 Results
res = [('1', 3.4, 30, 15, 'C18', '1.6', '12.4', '1.3', '210', chip('pass', 'ok')),
       ('2', 4.1, 29, 24, 'Phenyl-hexyl', '2.1', '18.9', '1.4', '190', chip('pass', 'ok')),
       ('3', 3.3, 40, 25, 'Polar-embedded', '1.2', '17.2', '2.4', '230', chip('tailing &gt; 2.0', 'bad')),
       ('4', 3.9, 38, 14, 'C18', '1.8', '11.0', '1.5', '260', chip('pass', 'ok')),
       ('5', 3.75, 34, 20, 'Phenyl-hexyl', '1.9', '15.3', '1.2', '205', chip('pass', 'ok'))]
RES_HEAD = ['Exp No', 'pH', 'Temp (°C)', 'Gradient (min)', 'Column', 'Resolution', 'Run time (min)', 'Tailing', 'Pressure (bar)', 'Status']
res1 = [('6', 3.6, 33, 22, 'Phenyl-hexyl', '2.4', '16.8', '1.2', '205', chip('pass', 'ok')),
        ('7', 3.1, 27, 19, 'C18', '2.0', '14.1', '1.3', '220', chip('pass', 'ok')),
        ('8', 5.2, 31, 12, 'Polar-embedded', '1.5', '9.8', '1.6', '240', chip('pass', 'ok'))]
sent = lambda rows: [list(r[:5]) + ['—'] * 4 + [chip('sent', 'w')] for r in rows]   # planned, no result yet
LEAVE = 'You can leave now: this experiment is saved under Projects and opens here again.'


def results_page(title, strip, file, summary, rows, note, primary='Train Model', disabled=False, reached=None, head=RES_HEAD):
    up = ('<div class="col-xl-6 col-lg-8 my-1"><label class="fs-12 open-sans open-sans-600 mb-1 text-muted">Empower Export / Filled Excel<span class=text-danger> *</span></label>' +
          filebox(file) + f'</div><div class="col-xl-6 col-lg-4 my-1 d-flex align-items-end fs-13 text-muted">{summary}</div>')
    return page(4, strip + full(card(title, up), card('Experiment Results', table(head, rows) + f'<div class="col-12 mt-2 fs-13">{note}</div>')) +
                footer_buttons(primary, disabled=disabled), reached)


SCREENS.append(('05-results', 1080, results_page('Upload Results · Round 0 (Starting Runs)', rounds(0, '5 of 8 runs done'), 'results_round0.xlsx', '5 of 5 runs matched',
    [list(r) for r in res], 'Best so far: <b>Exp 2</b> (resolution 2.1, 18.9 min). Exp 3 fails the tailing limit; the model still learns from it.')))
VARIANTS.append(('05-results--waiting', 1080, results_page('Upload Results · Round 0 (Starting Runs)', rounds(0, '5 runs sent · 0 of 8 done'), None, 'Waiting for the lab',
    sent(res), '<div class=why><b class=text-purple>Waiting for the lab:</b> 5 starting runs were sent to Empower. Upload the export when they finish. ' + LEAVE + '</div>', disabled=True)))
VARIANTS.append(('05-results--round1-waiting', 1080, results_page('Upload Results · Round 1', rounds(1, '3 runs sent · 5 of 8 done'), None, 'Waiting for the lab',
    [list(r) for r in res] + sent(res1), '<div class=why><b class=text-purple>Waiting for the lab:</b> the 3 runs of round 1 were sent to Empower. Upload the export when they finish. ' + LEAVE + '</div>',
    disabled=True, reached=5)))
VARIANTS.append(('05-results--round1', 1080, results_page('Upload Results · Round 1', rounds(1, '8 of 8 runs done'), 'results_round1.xlsx', '3 of 3 runs matched',
    [list(r) for r in res] + [list(r) for r in res1],
    'Best so far: <b>Exp 6</b> (resolution 2.4, 16.8 min). The target is met and the run budget is used, so the next step is to finish. With runs left, Train Model would start round 2.',
    primary='Proceed', reached=5)))
# results that need a decision before the model may use them
pick = lambda v: f'<div class="form-select form-select-sm fs-13" style=min-width:190px>{v}</div>'
chk = [['1', 3.4, 30, 15, 'C18', '1.6', '12.4', '1.3', '210', chip('matched', 'ok'), pick('Use')],
       ['2', 4.1, 29, 24, 'Phenyl-hexyl', '2.1', '18.9', '1.4', '190', chip('matched', 'ok'), pick('Use')],
       ['3', 3.3, 40, 25, 'Polar-embedded', '—', '—', '—', '—', chip('not in the file', 'bad'), pick('Run later')],
       ['4', 3.9, '36 <span class="fs-12 text-muted">(planned 38)</span>', 14, 'C18', '1.8', '11.0', '1.5', '260', chip('settings differ', 'w'), pick('Use the actual settings')],
       ['5', 3.75, 34, 20, 'Phenyl-hexyl', '0.4', '15.3', '1.2', '205', chip('matched', 'ok'), pick('Leave out · invalid run')]]
VARIANTS.append(('05-results--check', 1080, results_page('Upload Results · Round 0 (Starting Runs)', rounds(0, '5 runs sent · 3 of 8 done'), 'results_round0.xlsx',
    '4 of 5 runs matched · 1 missing · 1 with different settings', chk,
    '<div class=why><b class=text-purple>Check before training:</b> every run needs a decision. <b>Failed a limit</b> = the settings gave a bad result; keep it, the model learns from it. '
    '<b>Invalid run</b> = something went wrong in the lab (wrong vial, pump error); leave it out. A run done at different settings is used with the settings actually run.</div>',
    head=RES_HEAD[:-1] + ['Match', 'Decision'])))

# 6 Model & Next Runs
stats = ''.join(f'<div class="col-xl-4 col-md-4 my-1"><div class=stat><div class="fs-12 text-muted open-sans-600">{a}</div><div class=v>{b}</div><div class="fs-12">{c}</div></div></div>'
                for a, b, c in (('Best measured', 'Rs 2.1', 'Exp 2 · 18.9 min'), ('Model check', 'Rough', 'expected after 5 runs · off by 0.3 Rs on average'),
                                ('Stop rule', 'Keep going', 'best still improving · 5 of 8 runs used')))
imp = ''.join(f'<div class="col-12 my-1"><div class="d-flex justify-content-between fs-13"><span class=open-sans-600>{n}</span><span class=text-muted>{w}</span></div>'
              f'<div class=progress style=height:10px><div class=progress-bar style="width:{v}%;background:linear-gradient(90deg,#6900ef,#4c48f7)"></div></div></div>'
              for n, v, w in (('pH', 52, 'strong'), ('Column', 23, 'medium'), ('Gradient time', 15, 'weak'), ('Column temperature', 10, 'weak')))
# predicted = model estimate, not run yet; range = where about 9 in 10 runs at these settings should land; the scientist decides each run
nxt = [['6', 3.6, 33, 22, 'Phenyl-hexyl', '2.3 (2.1 – 2.5) ' + chip('predicted', 'p'), 'Close to the best run so far (Exp 2)', pick('Accept')],
       ['7', 3.1, 27, 19, 'C18', '2.0 (1.6 – 2.4) ' + chip('predicted', 'p'), 'Best area found so far for C18', pick('Accept')],
       ['8', 5.2, 31, 12, 'Polar-embedded', '1.7 (1.0 – 2.4) ' + chip('predicted', 'p'), 'Tests an area with no runs yet', pick('Accept')]]
MAP_BY_COLUMN = {   # heat shift (across, up, opacity factor) and run markers per column; matches the Figma variants
    'Phenyl-hexyl': (True, [('2', 4.1, 29, 'best'), ('6', 3.6, 33, 'next')]),
    'C18': ((-80, 87, 0.85), [('7', 3.1, 27, 'next')]),          # peak on run 7, its best guess
    'Polar-embedded': ((187, -10, 0.6), [('8', 5.2, 31, 'next')])}   # weak map; run 8 explores where it knows little


def model_next_runs(col='Phenyl-hexyl'):
    heat, dots = MAP_BY_COLUMN[col]
    return page(5,
        rounds(1, '5 of 8 runs done · 3 left') + full(card('Model Summary · Round 1', stats)) +
        split(card('Predicted Resolution Map', dd('Column', col, req=False, cols='col-xl-4 col-md-6') +
                   '<div class="col-12 mt-2">' + run_map(dots, w=860, h=340, heat=heat, zones=RULES_C18 if col == 'C18' else None) +
                   '<div class="fs-12 text-muted">' + ('Darker = higher predicted resolution · green = best measured · dashed = suggested next run' if col == 'Phenyl-hexyl'
                                                      else 'Darker = higher predicted resolution · dashed = suggested next run for this column') + '</div></div>'),
              card('Which Inputs Matter', imp + '<div class="col-12 mt-2 fs-13">pH drives most of the change in resolution so far.</div>'
                   '<div class="col-12 mt-1 fs-12 text-muted">Early estimate from 5 runs; it firms up with more runs. A model estimate, not a significance test (p-value).</div>'), 7) +
        full(card('Suggested Next Runs', tx('Runs per Round', '3', req=True) + dd('Focus', 'Balanced', req=False) +
                  tx('Run Budget (total runs)', '8', req=True) + tx('Runs Left', '3 of 8') +
                  table(['Exp No', 'pH', 'Temp (°C)', 'Gradient (min)', 'Column', 'Predicted resolution (likely range)', 'Why this run', 'Your decision'], nxt) +
                  '<div class="col-12 mt-2 d-flex align-items-center justify-content-between"><span class="fs-12 text-muted">Predicted = model estimate, not run yet; about 9 in 10 runs at these settings should land inside the range. '
                  'All suggested runs are inside the allowed region. Accept, edit or skip each run, or add your own.</span>' + btn('Add My Own Run', cls='ms-3') + '</div>')) +
        footer_buttons('Send to Empower', btn('Download Excel')))


SCREENS.append(('06-model-next-runs', 1420, model_next_runs()))
VARIANTS += [('06-model-next-runs--' + c.lower(), 1420, model_next_runs(c)) for c in ('C18', 'Polar-embedded')]

# 7 Narrow & Finish
BEST_SO_FAR = (1.6, 2.1, 2.1, 2.1, 2.1, 2.4, 2.4, 2.4)   # best resolution after each of the 8 budgeted runs (5 starting + 3 in round 1)


def best_chart(vals, target=None):
    bars = ''.join(f'<rect x={22 + i * 66} y={170 - rs * 60:.0f} width=48 height={rs * 60:.0f} rx=4 fill="{"#c9c6f7" if i < 5 else "#4c48f7"}"/>' for i, rs in enumerate(vals))
    line = (f'<line x1=14 y1={170 - target * 60:.0f} x2=546 y2={170 - target * 60:.0f} stroke="rgba(235,71,71,1)" stroke-dasharray=5,4 />'
            f'<text x=546 y={170 - target * 60 - 5:.0f} text-anchor=end font-size=11 font-weight=700 fill="rgba(235,71,71,1)">target {target}</text>') if target else ''
    return (f'<svg viewBox="0 0 560 200" width=100% xmlns=http://www.w3.org/2000/svg style="font-family:Open Sans,sans-serif">{bars}{line}'
            '<line x1=14 y1=171 x2=546 y2=171 stroke=#dcdaf5 /><text x=20 y=190 font-size=11 fill=#6c757d>Exp 1</text><text x=532 y=190 text-anchor=end font-size=11 fill=#6c757d>Exp 8</text></svg>')


chart = best_chart(BEST_SO_FAR)
best = table(['Input', 'Best setting', 'Narrowed range'], [['pH', '3.6', '3.4 – 3.8'], ['Column temperature', '33 °C', '31 – 36 °C'], ['Gradient time', '22 min', '20 – 24 min'], ['Column', 'Phenyl-hexyl', '—']])
kpis = ''.join(f'<div class="col-4 my-2"><div class=stat><div class="fs-12 text-muted open-sans-600">{a}</div><div class=v>{b}</div><div class=fs-12>{c}</div></div></div>'
               for a, b, c in (('Resolution', '2.4', 'target ≥ 2.0'), ('Run time', '16.8', 'min'), ('Tailing', '1.2', 'limit ≤ 2.0')))
SCREENS.append(('07-narrow-finish', 1080, page(6,
    split(card('Best Method Found', best + kpis), card('Best Result by Run', '<div class="col-12 mt-2">' + chart +
          '<div class="fs-12 text-muted">Light = starting runs · dark = Bayesian round 1 · best found at Exp 6 (Rs 2.4); the run budget of 8 is used.</div></div>'), 7) +
    full(card('Confirmation Runs', table(['Replicate', 'Resolution', 'Run time (min)', 'Tailing', 'Result'],
                                         [[str(i), r, t, f, chip('pass', 'ok')] for i, r, t, f in ((1, '2.4', '16.8', '1.2'), (2, '2.3', '16.9', '1.2'), (3, '2.4', '16.8', '1.3'))]))) +
    footer_buttons('Finish', btn('Download Report') + btn('Hand off to MODR', cls='ms-3')))))

# 7b the other ending: the run budget is used and the best run does not reach the target
tile = lambda a, b, c: f'<div class="col-4 my-2"><div class=stat><div class="fs-12 text-muted open-sans-600">{a}</div><div class=v>{b}</div><div class=fs-12>{c}</div></div></div>'
VARIANTS.append(('07-narrow-finish--not-met', 1200, page(6,
    full(card('Run Budget Used · Target Not Met', tile('Best run so far', 'Rs 1.8', 'Exp 5 · target ≥ 2.0 not reached') + tile('Run budget', '8 of 8', 'all runs used') +
              tile('Last 3 runs', 'No gain', 'best unchanged since Exp 5'))) +
    split(card('Best Run So Far', table(['Input', 'Setting'], [['pH', '3.75'], ['Column temperature', '34 °C'], ['Gradient time', '20 min'], ['Column', 'Phenyl-hexyl']])),
          card('Best Result by Run', '<div class="col-12 mt-2">' + best_chart((1.2, 1.5, 1.5, 1.7, 1.8, 1.8, 1.8, 1.8), target=2.0) +
               '<div class="fs-12 text-muted">Light = starting runs · dark = Bayesian round 1 · the best result stays under the target line.</div></div>'), 7) +
    full(card('What Next', table(['Option', 'What happens', ''], [
        ['<b>Add runs</b>', 'Raise the run budget; the model suggests another round. Best when the result was still improving.', btn('Add Runs')],
        ['<b>Change the inputs</b>', 'Widen a range, add an option or change a blocked rule. Runs already done are kept; any that now fall outside are marked.', btn('Edit Inputs')],
        ['<b>Change the goal</b>', 'Lower the target or switch the goal. The runs are scored again; no new lab work is needed for that.', btn('Edit Goal')],
        ['<b>Stop here</b>', 'Keep the best run so far and download the report with every run and decision.', btn('Download Report')]]))) +
    footer_buttons('Finish'))))

# 0 Experiments: where a scientist lands and comes back to; the status says what each experiment is waiting for
exps = [['<b>Product A</b> · 50 mg', 'Related Substances', 'Round 1', '5 of 8', chip('Waiting for results', 'w'), '14 Nov 2026', btn('Upload Results')],
        ['<b>Product B</b> · 10 mg', 'Assay', 'Round 0', '3 of 10', chip('Results need checking', 'bad'), '13 Nov 2026', btn('Check Results')],
        ['<b>Product C</b> · 25 mg', 'Related Substances', 'Round 1', '8 of 8', chip('Budget used · target not met', 'bad'), '11 Nov 2026', btn('Decide Next Step')],
        ['<b>Product D</b> · 100 mg', 'Dissolution', 'Finished', '8 of 8', chip('Best run found', 'ok'), '6 Nov 2026', btn('View Result')]]
VARIANTS.append(('00-experiments', 1080, page_plain(
    '<div class="d-flex justify-content-between align-items-center mt-1"><div class="sub-header-text open-sans-600">Bayesian Method Optimization · Experiments</div>' + btn('New Experiment', arrow=True) + '</div>' +
    full(card('Your Experiments', table(['Experiment', 'Test Name', 'Round', 'Runs done', 'Status', 'Last updated', 'Next step'], exps) +
              '<div class="col-12 mt-2"><div class=why><b class=text-purple>Leave and come back:</b> runs take time in the lab. Every experiment is saved at each step, and its status shows what it is waiting for.</div></div>')))))

os.makedirs(OUT, exist_ok=True)
chrome = sys.argv[1] if len(sys.argv) > 1 else None
for name, height, html in SCREENS + VARIANTS:
    os.makedirs(os.path.join(OUT, '_src'), exist_ok=True)
    path = os.path.join(OUT, '_src', name + '.html')   # page source; the PNG is the deliverable
    open(path, 'w', encoding='utf-8').write(html)
    if chrome:
        subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                        '--virtual-time-budget=8000', f'--window-size=1920,{height}', f'--screenshot={os.path.join(OUT, name + ".png")}',
                        'file:///' + path.replace('\\', '/')], check=False, capture_output=True, timeout=120)
print('wrote', len(SCREENS), 'screens and', len(VARIANTS), 'column variants to', OUT)

# ---- one self-contained viewer (gallery + click-through prototype), see tools/build_viewer.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_viewer
build_viewer.write(OUT, [(n, h) for n, h, _ in SCREENS], [(n, h) for n, h, _ in VARIANTS], chrome, SIGNATURE)
