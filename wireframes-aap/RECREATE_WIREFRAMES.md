# Recreate the Bayesian Method Optimization wireframes from scratch

You are rebuilding **7 static screen images** plus **one HTML viewer** that shows them together. No backend, no interactions, no clicking. Everything you need is in this file. Follow it exactly; where it gives a value, use that value.

---

## 1. What this is (context in 6 lines)

- **AAP** (Advanced Analytical Program) is an internal pharma web app with a purple Bootstrap 5 look. One of its modules, "Intelligent Analytical Experimentation", is a left-sidebar wizard for planning lab experiments.
- We are designing a new module card, **"Bayesian Method Optimization"**, for tuning an HPLC method (a lab instrument that separates chemicals). It reuses the exact AAP page look; only the module title, sidebar steps and card contents change.
- The method has 3 continuous inputs (pH, column temperature, gradient time) and 1 categorical input (column type). The aim is good separation (resolution Rs ≥ 2.0) in a short run time.
- The flow: describe the product → define inputs and outputs → block unsafe setting combinations → generate starting runs → upload results → the model suggests the next runs (repeat) → narrow down and confirm the best method.
- All numbers on the screens are **made-up example values** for illustration.
- **Units are metric everywhere:** temperature in °C, time in min, pressure in bar, strength in mg; pH has no unit. Never use °F, psi or inches, and keep every unit exactly as written in this file.
- Output: `01-product-details.png` … `07-narrow-finish.png`, each 3840 px wide (1920 CSS px at 2× scale), plus `wireframes.html`. Section 9 optionally adds a clickable, animated prototype on top.

---

## 2. How to build

1. Write one HTML file per screen using **Bootstrap 5.3.7** from the CDN, then the AAP CSS in section 3 (it must load **after** Bootstrap).
2. Font: **Open Sans, weights 400 and 700 only.** Do not load 500 or 600. The real app embeds only 400 and 700, so text marked 500 renders as 400 and text marked 600 renders as 700. Loading 600 would make labels look wrong.
3. Screenshot each page with headless Chrome at 1920 px width and 2× scale, using the heights in section 6:
   ```
   chrome --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --virtual-time-budget=8000 --window-size=1920,<HEIGHT> --screenshot=<NAME>.png file:///<path>/<NAME>.html
   ```
   Use absolute paths on both sides (on Windows: `--screenshot=C:\...\NAME.png` and `file:///C:/.../NAME.html`). At 1920 px, the root font size is 16 px. The app's CSS shrinks it below 1600 px, so render at exactly 1920.
4. Build `wireframes.html` from the PNGs (section 7).

A Python script that writes the 7 HTML files from string templates, runs Chrome and then writes the viewer is the simplest way.

---

## 3. CSS (put after Bootstrap, in a `<style>` block)

```css
/* fonts + page (font-synthesis:none matters: no fake italics, so the <em> mandatory note renders upright) */
:root{line-height:1.5;font-weight:400;font-synthesis:none;text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}
body{padding:0!important;margin:0!important;font-family:"Open Sans",sans-serif!important;background-color:#faf5f5!important}
:root{--open-sans:"Open Sans",sans-serif;--color-4:rgba(224,249,226,.5);--color-5:rgba(48,171,48,1);--color-6:rgba(249,224,224,.5);--color-7:rgba(235,71,71,1)}
@media (max-width:1600px){html{font-size:95%}}
@media (max-width:1400px){html{font-size:90%}}

/* AAP classes (copied from the live app) */
.text-purple{color:#4c48f7!important}
.open-sans{font-family:var(--open-sans)}
.open-sans-500{font-weight:500!important}
.open-sans-600{font-weight:600!important}
.fs-12{font-size:12px!important}
.fs-13{font-size:13px!important}
.fs-22{font-size:22px!important}
.bg-purple{background:linear-gradient(90deg,#4c48f7 -68.99%,#3200d8 152.74%)}
.bg-drl-color-6{background:linear-gradient(177deg,#2d2a91 -.51%,#4c48f7 240.59%)!important;color:#fff}
.page-header-text{font-size:1.4rem}
.sub-header-text{font-size:1.2rem!important}
.lable-class{font-size:.9rem!important}               /* sic: "lable" is the app's spelling */
.dropdown-box{padding:.35rem .8rem!important;font-size:.9rem!important}      /* this is the one that applies at 1920 px */
@media (max-width:1600px){.dropdown-box{padding:.35rem .8rem!important}}
@media (max-width:1500px){.dropdown-box{padding:.38rem .8rem!important;font-size:.85rem!important}}
.form-control:focus{border-color:#bfbef5!important;box-shadow:0 0 0 .25rem #bfbef5!important}
.click-btn{display:flex;min-width:150px;max-width:400px;height:35px;cursor:pointer;justify-content:center;align-items:center;margin:.1rem;line-height:20px;border-radius:5em;text-align:center;text-decoration:none;box-sizing:border-box;font-weight:500;white-space:nowrap;flex-wrap:nowrap}
.btn-style5{position:relative;font-size:.85rem!important;color:#fff!important;background:linear-gradient(135deg,#6900efbf,#4c48f7bf);backdrop-filter:blur(14px) saturate(150%);border:1px solid rgba(255,255,255,.3);box-shadow:0 4px 16px #4c48f740,inset 0 1px #ffffff4d;overflow:hidden}

/* extra components for the Bayesian screens */
.tbl th{font-weight:700!important;font-size:13px;color:#495057;background:#f8f9fa}.tbl td{font-size:13px}
.chip{display:inline-block;padding:1px 10px;border-radius:5em;font-size:12px;font-weight:700}
.chip-ok{background:var(--color-4);color:var(--color-5)}.chip-bad{background:var(--color-6);color:var(--color-7)}
.chip-p{background:#ece9ff;color:#4c48f7}.chip-w{background:#fff4d6;color:#8a6200}
.why{background:rgb(225,227,255);border-radius:.5rem;padding:.55rem .8rem;font-size:13px}
.stat{background:#f6f5ff;border-radius:1rem;padding:.8rem 1rem}.stat .v{font-size:1.6rem;font-weight:700;color:#3a0085;line-height:1.2}
```

---

## 4. Page shell (identical on every screen)

There is no footer: the real AAP page has one (support email, "Powered by DPEx"), but these wireframes leave it out on purpose. Replace `{{LOGO}}` with the data URI in Appendix A, `{{SIDEBAR}}` with section 4.1 and `{{CONTENT}}` with the screen's content.

```html
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>AAP</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.7/dist/css/bootstrap.min.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;700&display=swap">
<style>/* section 3 CSS */</style></head>
<body><!-- made by Akshay Agrawal, intern at DRL --><div id="root">

<nav class="navbar bg-purple fixed-top px-2"><div class="container-fluid" style="flex-wrap:nowrap">
 <a class="navbar-brand d-flex justify-content-between" href="#"><img alt="App Logo" width="120" height="30" class="my-auto" src="{{LOGO}}">
  <div class="my-auto mx-2 px-2 text-white page-header-text open-sans-600" style="border-left:3px solid white">Bayesian Method Optimization</div></a>
 <div class="d-flex"><ul class="navbar-nav d-flex flex-row align-items-center text-white open-sans-600">
  <li class="nav-item ms-3"><a class="d-flex text-white text-decoration-none" href="#"><svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 16 16" class="me-2 fs-22 my-auto" height="1em" width="1em" xmlns="http://www.w3.org/2000/svg"><path d="M.54 3.87.5 3a2 2 0 0 1 2-2h3.672a2 2 0 0 1 1.414.586l.828.828A2 2 0 0 0 9.828 3h3.982a2 2 0 0 1 1.992 2.181l-.637 7A2 2 0 0 1 13.174 14H2.826a2 2 0 0 1-1.991-1.819l-.637-7a2 2 0 0 1 .342-1.31zM2.19 4a1 1 0 0 0-.996 1.09l.637 7a1 1 0 0 0 .995.91h10.348a1 1 0 0 0 .995-.91l.637-7A1 1 0 0 0 13.81 4zm4.69-1.707A1 1 0 0 0 6.172 2H2.5a1 1 0 0 0-1 .981l.006.139q.323-.119.684-.12h5.396z"></path></svg><div class="my-auto">Projects</div></a></li>
  <li class="nav-item ms-3"><a class="d-flex text-white text-decoration-none" href="#"><div class="d-flex align-items-center"><svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 512 512" class="me-2 fs-22 my-auto" height="1em" width="1em" xmlns="http://www.w3.org/2000/svg"><path fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="32" d="M80 212v236a16 16 0 0 0 16 16h96V328a24 24 0 0 1 24-24h80a24 24 0 0 1 24 24v136h96a16 16 0 0 0 16-16V212"></path><path fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="32" d="M480 256 266.89 52c-5-5.28-16.69-5.34-21.78 0L32 256m368-77V64h-48v69"></path></svg><div class="my-auto">Home</div></div></a></li>
  <li class="nav-item ms-3 d-flex position-relative align-items-center"><a class="nav-link dropdown-toggle text-white d-flex align-items-center py-0" href="#"><svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 16 16" class="me-2 fs-22 my-auto" height="1em" width="1em" xmlns="http://www.w3.org/2000/svg"><path d="M8 15A7 7 0 1 1 8 1a7 7 0 0 1 0 14m0 1A8 8 0 1 0 8 0a8 8 0 0 0 0 16"></path><path d="M5.255 5.786a.237.237 0 0 0 .241.247h.825c.138 0 .248-.113.266-.25.09-.656.54-1.134 1.342-1.134.686 0 1.314.343 1.314 1.168 0 .635-.374.927-.965 1.371-.673.489-1.206 1.06-1.168 1.987l.003.217a.25.25 0 0 0 .25.246h.811a.25.25 0 0 0 .25-.25v-.105c0-.718.273-.927 1.01-1.486.609-.463 1.244-.977 1.244-2.056 0-1.511-1.276-2.241-2.673-2.241-1.267 0-2.655.59-2.75 2.286m1.557 5.763c0 .533.425.927 1.01.927.609 0 1.028-.394 1.028-.927 0-.552-.42-.94-1.029-.94-.584 0-1.009.388-1.009.94"></path></svg><div class="my-auto">Help</div></a></li>
  <li class="nav-item ms-3 d-flex align-items-center"><span style="display:inline-flex"><div class="text-uppercase" style="background:rgb(223,217,255);font-weight:700;color:rgb(105,0,239);padding:0.25rem 0.35rem;border-radius:30%">AA</div></span></li>
  <li class="nav-item ms-3 d-flex"><svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 16 16" class="me-2 fs-22 my-auto" height="1em" width="1em" xmlns="http://www.w3.org/2000/svg"><path d="M8.538 1.02a.5.5 0 1 0-.076.998 6 6 0 1 1-6.445 6.444.5.5 0 0 0-.997.076A7 7 0 1 0 8.538 1.02"></path><path d="M7.096 7.828a.5.5 0 0 0 .707-.707L2.707 2.025h2.768a.5.5 0 1 0 0-1H1.5a.5.5 0 0 0-.5.5V5.5a.5.5 0 0 0 1 0V2.732z"></path></svg><div class="my-auto">Logout</div></li>
 </ul></div></div></nav>

<div class="row g-0">
 {{SIDEBAR}}
 <div class="col-lg-10 offset-lg-2 p-4 pb-5" style="background:rgb(225,227,255);position:absolute;top:56px;right:0px;bottom:0px;overflow-y:auto">
  {{CONTENT}}
 </div>
</div>

</div></body></html>
```

### 4.1 Sidebar

Steps, in order: `Product Details`, `Inputs & Outputs`, `Safe Limits`, `Starting Design`, `Results`, `Model & Next Runs`, `Narrow & Finish`. Show no numbers and no icons.

**Steps unlock one at a time, in order.** On screen N:
- step N is the white pill with dark text;
- the steps before it are white text at full opacity (done, so they can be revisited);
- the steps after it are white text at **opacity 0.5** with `cursor:not-allowed` (locked). The user can't jump ahead.

```html
<div class="col-lg-2 bg-drl-color-6 py-4 my-5 overflow-auto position-fixed vh-100"><ul class="list-unstyled mb-0">
  <!-- done step (before the current one) -->
  <li class="mx-2"><div class="btn border-0 text-start rounded-5 w-100 p-2" style="cursor:pointer"><div class="d-flex mx-2 fs-12 open-sans-600 text-white" style="opacity:1"><div class="mx-2">Product Details</div></div></div></li>
  <!-- current step -->
  <li class="mx-2"><div class="btn border-0 text-start rounded-5 w-100 p-2 bg-white" style="cursor:pointer"><div class="d-flex mx-2 fs-12 open-sans-600 text-dark" style="opacity:1"><div class="mx-2">Inputs &amp; Outputs</div></div></div></li>
  <!-- locked step (after the current one) -->
  <li class="mx-2"><div class="btn border-0 text-start rounded-5 w-100 p-2" style="cursor:not-allowed"><div class="d-flex mx-2 fs-12 open-sans-600 text-white" style="opacity:.5"><div class="mx-2">Safe Limits</div></div></div></li>
  ...
</ul></div>
```

So on screen 1 all six other steps are dimmed, and on screen 7 none are.

---

## 5. Components

**Layouts**
- Full width: `<div class="row"><div class="col-md-12">CARDS</div></div>`
- Split: `<div class="row"><div class="col-lg-7">LEFT CARD</div><div class="col-lg-5">RIGHT CARD</div></div>`

**Card** (title + (i) icon, body is a Bootstrap row; the mandatory note only where the screen says so):
```html
<div class="card border-0 rounded-4 p-3 my-3">
 <div class="d-flex justify-content-between"><div class="sub-header-text open-sans-600 d-flex">TITLE<span class="ms-1"><svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 24 24" height="20" width="20" xmlns="http://www.w3.org/2000/svg"><path fill="none" d="M0 0h24v24H0V0z"></path><path d="M11 7h2v2h-2V7zm0 4h2v6h-2v-6zm1-9C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8z"></path></svg></span></div></div>
 <div class="row collapse show">BODY</div>
 <div class="text-danger open-sans-600 mt-2 fs-12"><em> Fields marked with an asterisk (*) are mandatory.</em></div>  <!-- only if mandatory -->
</div>
```

**Dropdown field** (looks like a select, shows the chosen value). Default COLS = `col-xl-3 col-lg-4 col-md-4 col-sm-6`. A required field adds ` <span class="text-danger">*</span>` after the label.
```html
<div class="COLS my-1"><div class="dropdown-wrapper"><label class="lable-class open-sans-500 text-muted">LABEL <span class="text-danger">*</span></label>
 <div class="pe-4 dropdown-box form-select position-relative" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:flex;align-items:center">VALUE</div></div></div>
```

**Text field** (same default COLS; a required one adds `<span class="text-danger"> *</span>` right after the label text):
```html
<div class="COLS my-1"><div><label class="fs-12 open-sans open-sans-600 mb-1 text-muted">LABEL<span class="text-danger"> *</span></label>
 <input class="form-control fs-13" placeholder="PLACEHOLDER" type="text" value="VALUE"></div></div>
```

**Button**: `<button type="button" class="click-btn btn-style5 EXTRA">LABEL</button>`

**Arrows** (Font Awesome paths, 1em):
- Left, used before "Back": `<svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 448 512" class="me-1" height="1em" width="1em" xmlns="http://www.w3.org/2000/svg"><path d="M257.5 445.1l-22.2 22.2c-9.4 9.4-24.6 9.4-33.9 0L7 273c-9.4-9.4-9.4-24.6 0-33.9L201.4 44.7c9.4-9.4 24.6-9.4 33.9 0l22.2 22.2c9.5 9.5 9.3 25-.4 34.3L136.6 216H424c13.3 0 24 10.7 24 24v32c0 13.3-10.7 24-24 24H136.6l120.5 114.8c9.8 9.3 10 24.8.4 34.3z"></path></svg>`
- Right, used after the proceed label, with `class="ms-1"`: `<svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 448 512" class="ms-1" height="1em" width="1em" xmlns="http://www.w3.org/2000/svg"><path d="M190.5 66.9l22.2-22.2c9.4-9.4 24.6-9.4 33.9 0L441 239c9.4 9.4 9.4 24.6 0 33.9L246.6 467.3c-9.4 9.4-24.6 9.4-33.9 0l-22.2-22.2c-9.5-9.5-9.3-25 .4-34.3L311.4 296H24c-13.3 0-24-10.7-24-24v-32c0-13.3 10.7-24 24-24h287.4L190.9 101.2c-9.8-9.3-10-24.8-.4-34.3z"></path></svg>`

**Bottom button row** (below the cards on every screen). EXTRA_BUTTONS are optional and sit just left of the proceed button. The proceed button is always enabled (full opacity).
```html
<div class="d-flex justify-content-between align-items-center my-2">
 <div><button type="button" class="click-btn btn-style5">LEFT_ARROWBack</button></div>  <!-- no space before "Back"; the proceed label keeps its space before the arrow -->

 <div class="d-flex">EXTRA_BUTTONS<button type="button" class="click-btn btn-style5 ms-3">PROCEED_LABEL RIGHT_ARROW</button></div>
</div>
```

**Table**:
```html
<div class="col-12 my-1"><div class="table-responsive"><table class="table table-bordered align-middle mb-0 tbl">
 <thead><tr><th>…</th></tr></thead><tbody><tr><td>…</td></tr></tbody></table></div></div>
```

**Other pieces**
- Chip: `<span class="chip chip-ok">pass</span>`. Kinds: `ok` green, `bad` red, `p` purple, `w` amber.
- Explanation box: `<div class="col-12 mt-2"><div class="why"><b class="text-purple">Heading:</b> text</div></div>`
- Stat tile: `<div class="COLS my-1"><div class="stat"><div class="fs-12 text-muted open-sans-600">LABEL</div><div class="v">VALUE</div><div class="fs-12">SUBTEXT</div></div></div>`
- Small heading inside a card: `<div class="col-12 fs-13 open-sans-600 text-muted mt-1">Continuous</div>`

---

## 6. The 7 screens

Every screen = page shell + sidebar (current step highlighted) + CONTENT. In the field lists below, `*` means required, "dd" means dropdown field and "tx" means text field. COLS is the default unless given.

**Conventions (apply to all screens):**
- Everything listed for a card (fields, small headings, explanation boxes, tables, notes) goes inside that card's `row collapse show` body, in the order listed.
- When fields repeat in rows (inputs, outputs, rules), every row repeats its labels.
- `—` in a value or cell is a literal em dash that is shown. An empty cell or value means empty. Text fields with no placeholder given have `placeholder=""`.
- Text in "quotes" is shown without the quote marks. The **bold** part of an explanation box is its `<b class="text-purple">` heading.
- When buttons are listed as "A and B (`ms-3`)", only the last button gets `ms-3`.
- Chips are raw HTML inside table cells; escape other cell text normally (`>` as `&gt;`).
- The "mandatory" note appears only on screens 1 and 2, as stated there; never on other cards, even ones with required fields.
- The Goal field on screen 1 is cut off at 1920 px ("…in the shorte"). That is expected and matches the real app.

### Screen 1 · `01-product-details.png` · height 1080 · sidebar step 1
- Full-width card **"Product Details"** (mandatory note: yes). It mirrors the real AAP page, filled in:
  - dd Vertical* = `API`; dd Product* = `Product A`; dd Stage* = `Optimization`; dd Market* = `India`
  - dd Test Name* = `Related Substances`; dd Instrumentation* = `HPLC`
  - tx Strength: empty, placeholder `Enter Strength`
  - tx Goal* = `Separate API from Impurity A with Rs ≥ 2.0 in the shortest run`, placeholder `Enter Goal`, COLS `col-xl-3 col-lg-8 col-md-8 col-sm-6`
- Bottom row: Back / **Proceed**.

### Screen 2 · `02-inputs-outputs.png` · height 1330 · step 2
- Row above the cards: `<div class="d-flex justify-content-end mt-1">` containing the buttons **Export Excel** and **Upload Excel** (`ms-3`).
- Full-width card **"Critical Procedure Parameters (Inputs)"** (mandatory note: yes):
  - Small heading `Continuous` (mt-1), then 3 rows of 4 tx fields: Name*, Lower*, Upper*, Units

    | Name | Lower | Upper | Units |
    |---|---|---|---|
    | pH | 2.5 | 7.5 | — |
    | Column temperature | 25 | 45 | °C |
    | Gradient time | 10 | 30 | min |
  - Small heading `Categorical` (use `mt-3`), then tx Name* = `Column`; tx `Options (comma-separated)`* = `C18, Phenyl-hexyl, Polar-embedded`, COLS `col-xl-9 col-lg-8 col-md-8 col-sm-6`
  - Explanation box: **Starting design:** "all inputs continuous → Latin hypercube; any categorical input, or any blocked combination (Safe Limits) → Fast Flexible Filling."
- Full-width card **"Critical Procedure Attributes (Outputs)"** (no mandatory note). Each of 4 rows has dd CPA* (default COLS), dd Goal* (default COLS), then tx Lower, tx Upper and tx Units (each `col-xl-2 col-lg-4 col-md-4 col-sm-6`, not required):

  | CPA | Goal | Lower | Upper | Units |
  |---|---|---|---|---|
  | Critical pair resolution | Maximize | 2.0 | | — |
  | Run time | Minimize | | | min |
  | Tailing factor | Must-pass | | 2.0 | — |
  | Back pressure | Must-pass | | 400 | bar |

  Then `<div class="col-12 mt-2 fs-12 text-muted">`: "Maximize / Minimize = make as high or as low as possible · Must-pass = a run fails if it is outside the limit."
- Bottom row: Back / **Proceed**.

### Screen 3 · `03-safe-limits.png` · height 1080 · step 3
- Split 7 / 5.
- Left card **"Blocked Combinations"**:
  - `<div class="col-12 fs-13 text-muted mb-1">`: "Settings that must never be run together. Rule 1 (both must be true):"
  - Six fields, COLS `col-xl-4 col-lg-4 col-md-4 col-sm-6`: dd Input* = `pH`, dd Condition* = `is above`, tx Value* = `4.2`, dd Input* = `Column temperature`, dd Condition* = `is above`, tx Value* = `40`
  - `<div class="col-12 fs-13 text-muted mt-3 mb-1">`: "Rule 2 (both must be true):"
  - Six more fields, same COLS: dd Input* = `Column`, dd Condition* = `is`, **dd** Value* = `C18` (a dropdown, because Column is categorical), dd Input* = `pH`, dd Condition* = `is above`, tx Value* = `6.5`
  - `<div class="col-12 mt-2">` with the button **Add Rule**
  - Explanation box (`col-12 mt-3`): **Effect on the starting design:** "because combinations are blocked, Fast Flexible Filling will be used. It places runs only inside the allowed region of each column; a Latin hypercube slices the full ranges and could put a run in a blocked zone."
- Right card **"Search Area"**:
  - dd `Column` (not required) = `C18`, COLS `col-xl-4 col-md-6`
  - `<div class="col-12 mt-2">` + run map (section 6.8), default size, no dots, drawn with **two labelled zones** (section 6.8, step 5b): Rule 1 = pH above 4.2 and temperature above 40, label `Rule 1`; Rule 2 = pH above 6.5 at every temperature, label `Rule 2 · C18`
  - Inside the same div, under the map, `<div class="fs-12 text-muted">`: "Showing C18. Rule 1 applies to every column; Rule 2 only to C18, so Phenyl-hexyl and Polar-embedded show Rule 1 only."
- Bottom row: Back / **Proceed**.

### Screen 4 · `04-starting-design.png` · height 1080 · step 4
- Full-width card **"Starting Design"** (COLS for all three fields `col-xl-4 col-lg-6 col-md-6`):
  - dd `Starting Design` (not required) = `Fast Flexible Filling`
  - dd `No. of Starting Runs`* = `5` (a dropdown: the user picks 1, 2, 3, 4 or 5)
  - dd `Start from Earlier Runs` (not required) = `No`
  - Explanation box: **Why Fast Flexible Filling:** "Column is a categorical input and 2 combinations are blocked. FFF places runs at the centres of evenly spread clusters, only inside the allowed region, and shares the columns across the runs. (All continuous and nothing blocked would give a centred maximin Latin hypercube.)"
- Split 7 / 5:
  - Left card **"Starting Runs"**, a table:

    | Exp No | pH | Column temperature (°C) | Gradient time (min) | Column | Check |
    |---|---|---|---|---|---|
    | 1 | 3.4 | 30 | 15 | C18 | chip ok "allowed" |
    | 2 | 4.1 | 29 | 24 | Phenyl-hexyl | chip ok "allowed" |
    | 3 | 3.3 | 40 | 25 | Polar-embedded | chip ok "allowed" |
    | 4 | 3.9 | 38 | 14 | C18 | chip ok "allowed" |
    | 5 | 3.75 | 34 | 20 | Phenyl-hexyl | chip ok "allowed" |
  - Right card **"Run Map"**: `<div class="col-12 mt-2">` + run map (default size) with **labelled zones** Rule 1 and Rule 2 · C18 (section 6.8, step 5b; C18 runs appear on this map), and 5 "run" dots numbered 1–5 at the (pH, temperature) of each row.
- Bottom row: Back / extra button **Download Excel** (class `me-0`, harmless) / proceed **Send to Empower**.

### Screen 4b · `04-starting-design--earlier.png` · height 1330 · step 4 (earlier results imported)
This screen is what step 4 looks like when **Start from Earlier Runs = Yes**. The user imports earlier test results; the tool checks which can be used, maps the coverage and suggests top-up runs only in the gaps. It is not in the sidebar order; it replaces screen 4.
- Full-width card **"Starting Design"** (same fields as screen 4, but Start from Earlier Runs = `Yes`):
  - dd `Starting Design` (not required) = `Fast Flexible Filling`; dd `No. of Starting Runs`* = `5` (dropdown, 1–5); dd `Start from Earlier Runs` (not required) = `Yes` (all three COLS `col-xl-4 col-lg-6 col-md-6`)
  - Explanation box: **Using earlier results:** "4 earlier runs imported and checked; 2 can be used. 5 starting runs wanted − 2 usable earlier runs = 3 top-up runs, placed by Fast Flexible Filling in the gaps the earlier runs left, only inside the allowed region."
- Full-width card **"Earlier Results"**:
  - File field (template below, as on screen 5) labelled `Earlier Results (Empower export or Excel)` + required star; beside it `<div class="col-xl-6 col-lg-4 my-1 d-flex align-items-end fs-13 text-muted">`: `earlier_runs_2026-10.xlsx · 4 runs read`
  - Table:

    | Exp | pH | Temp (°C) | Gradient (min) | Column | Resolution | Use | Reason |
    |---|---|---|---|---|---|---|---|
    | E1 | 3.0 | 28 | 18 | C18 | 1.5 | chip ok "used" | Inside the ranges, same method |
    | E2 | 4.6 | 36 | 20 | Phenyl-hexyl | 1.9 | chip ok "used" | Inside the ranges, same method |
    | E3 | 6.8 | 30 | 15 | C18 | 1.1 | chip bad "not used" | Blocked: C18 with pH above 6.5 (Rule 2) |
    | E4 | 3.5 | 50 | 22 | Polar-embedded | 1.4 | chip bad "not used" | Outside the temperature range (25–45 °C) |
- Split 7 / 5:
  - Left card **"Top-up Runs"**, a table (same columns as screen 4): `1 · 5.5 · 30 · 12 · Polar-embedded`, `2 · 3.2 · 41 · 26 · C18`, `3 · 6.0 · 26 · 24 · Phenyl-hexyl`, each with chip ok "allowed".
  - Right card **"Coverage Map"**: `<div class="col-12 mt-2">` + run map (default size) with labelled zones Rule 1 and Rule 2 · C18; **"old"** dots E1 at (3.0, 28) and E2 at (4.6, 36); "run" dots 1–3 at the top-up settings. Under it `<div class="fs-12 text-muted">`: "Grey = usable earlier runs · purple = top-up runs placed in the gaps".
- Bottom row: Back / extra button **Download Excel** (class `me-0`) / proceed **Send to Empower**.

### Screen 5 · `05-results.png` · height 1080 · step 5
- Full-width card **"Upload Results · Round 0 (Starting Runs)"**:
  - **File field template** (used here and on 4b): `<div class="col-xl-6 col-lg-8 my-1"><label class="fs-12 open-sans open-sans-600 mb-1 text-muted">LABEL<span class="text-danger"> *</span></label><input class="form-control fs-13" type="file"></div>` (no inner `<div>`). Here LABEL = `Empower Export / Filled Excel`.
  - `<div class="col-xl-6 col-lg-4 my-1 d-flex align-items-end fs-13 text-muted">`: `results_round0.xlsx · 5 of 5 runs matched`
- Full-width card **"Experiment Results"**, a table:

  | Exp No | pH | Temp (°C) | Gradient (min) | Column | Resolution | Run time (min) | Tailing | Pressure (bar) | Status |
  |---|---|---|---|---|---|---|---|---|---|
  | 1 | 3.4 | 30 | 15 | C18 | 1.6 | 12.4 | 1.3 | 210 | chip ok "pass" |
  | 2 | 4.1 | 29 | 24 | Phenyl-hexyl | 2.1 | 18.9 | 1.4 | 190 | chip ok "pass" |
  | 3 | 3.3 | 40 | 25 | Polar-embedded | 1.2 | 17.2 | 2.4 | 230 | chip bad "tailing > 2.0" |
  | 4 | 3.9 | 38 | 14 | C18 | 1.8 | 11.0 | 1.5 | 260 | chip ok "pass" |
  | 5 | 3.75 | 34 | 20 | Phenyl-hexyl | 1.9 | 15.3 | 1.2 | 205 | chip ok "pass" |

  Then `<div class="col-12 mt-2 fs-13">`: "Best so far: <b>Exp 2</b> (resolution 2.1, 18.9 min). Exp 3 fails the tailing limit; the model still learns from it." (`Exp 2` in a plain `<b>`.)
- Bottom row: Back / proceed **Train Model**.

### Screen 6 · `06-model-next-runs.png` · height 1420 · step 6
- Full-width card **"Model Summary · Round 1"**: 3 stat tiles, COLS `col-xl-4 col-md-4`:
  - `Best measured` / `Rs 2.1` / `Exp 2 · 18.9 min`
  - `Model check` / `Rough` / `expected after 5 runs · off by 0.3 Rs on average`
  - `Stop rule` / `Keep going` / `best still improving · 5 of 8 runs used`
- Split 7 / 5:
  - Left card **"Predicted Resolution Map"**:
    - dd `Column` (not required) = `Phenyl-hexyl`, COLS `col-xl-4 col-md-6`
    - `<div class="col-12 mt-2">` with a run map of size **w=860, h=340, with heat**. Dots: "best" #2 at (4.1, 29) and "next" #6 at (3.6, 33).
    - Under the map, `<div class="fs-12 text-muted">`: "Darker = higher predicted resolution · green = best measured · dashed = suggested next run"
  - Right card **"Which Inputs Matter"**: 4 rows. Each row is `<div class="col-12 my-1">` containing:
    - a line `<div class="d-flex justify-content-between fs-13"><span class="open-sans-600">NAME</span><span class="text-muted">V%</span></div>`
    - a bar `<div class="progress" style="height:10px"><div class="progress-bar" style="width:V%;background:linear-gradient(90deg,#6900ef,#4c48f7)"></div></div>`

    Values: pH 52, Column 23, Gradient time 15, Column temperature 10. Then `<div class="col-12 mt-2 fs-13">`: "pH drives most of the change in resolution so far."
- Full-width card **"Suggested Next Runs"**:
  - tx `Runs per Round`* = `3`; dd `Focus` (not required) = `Balanced`; tx `Run Budget (total runs)`* = `8`; tx `Runs Left` = `3 of 8` (all four default COLS, one row). The user chooses both the run budget and the runs per round; 5 starting runs + 3 in round 1 = the budget of 8.
  - Table:

    | Exp No | pH | Temp (°C) | Gradient (min) | Column | Predicted resolution | Why |
    |---|---|---|---|---|---|---|
    | 6 | 3.6 | 33 | 22 | Phenyl-hexyl | 2.3 ± 0.2 | chip p "best guess" |
    | 7 | 3.1 | 27 | 19 | C18 | 2.0 ± 0.4 | chip p "best guess" |
    | 8 | 5.2 | 31 | 12 | Polar-embedded | 1.7 ± 0.7 | chip w "explore" |
  - Then `<div class="col-12 mt-2 fs-12 text-muted">`: "All suggested runs are inside the allowed region. Explore runs test settings the model is unsure about."
- Bottom row: Back / extra button **Download Excel** / proceed **Send to Empower**.

### Screen 7 · `07-narrow-finish.png` · height 1080 · step 7
- Split 7 / 5:
  - Left card **"Best Method Found"**:
    - Table:

      | Input | Best setting | Narrowed range |
      |---|---|---|
      | pH | 3.6 | 3.4 – 3.8 |
      | Column temperature | 33 °C | 31 – 36 °C |
      | Gradient time | 22 min | 20 – 24 min |
      | Column | Phenyl-hexyl | — |
    - Then 3 stat tiles, COLS `col-4` with `my-2` instead of `my-1`: `Resolution` / `2.4` / `target ≥ 2.0`; `Run time` / `16.8` / `min`; `Tailing` / `1.2` / `limit ≤ 2.0`.
  - Right card **"Best Result by Run"**: `<div class="col-12 mt-2">` with the bar chart (section 6.9), then `<div class="fs-12 text-muted">`: "Light = starting runs · dark = Bayesian round 1 · best found at Exp 6 (Rs 2.4); the run budget of 8 is used."
- Full-width card **"Confirmation Runs"**, a table:

  | Replicate | Resolution | Run time (min) | Tailing | Result |
  |---|---|---|---|---|
  | 1 | 2.4 | 16.8 | 1.2 | chip ok "pass" |
  | 2 | 2.3 | 16.9 | 1.2 | chip ok "pass" |
  | 3 | 2.4 | 16.8 | 1.3 | chip ok "pass" |
- Bottom row: Back / extra buttons **Download Report** and **Hand off to MODR** (`ms-3`) / proceed **Finish**.

### 6.8 Run map (inline SVG, used on screens 3, 4, 4b and 6)

The map shows pH across (2.5 → 7.5) and column temperature up (25 → 45 °C). The default size is w=560, h=250. Draw in this order:

1. `<svg viewBox="0 0 w h" width="100%" style="font-family:Open Sans,sans-serif">`
2. **Plot area:** rect x=40, y=10, width=w−60, height=h−50, rx=8, fill `#fbfbff`, stroke `#dcdaf5`.
3. **Coordinate mapping:** `X(ph) = 40 + (ph − 2.5)/5 · (w − 60)`; `Y(t) = 10 + (45 − t)/20 · (h − 50)`.
4. **Heat (screen 6 only):**
   - Divide the plot area into a 30 × 30 grid. For the cell in row r (counted from the top) and column c, let x = (c+0.5)/30 and y = 1 − (r+0.5)/30.
   - Compute v = exp(−((x−0.22)²/0.03 + (y−0.40)²/0.06)).
   - If v > 0.04 (test the unscaled v), draw the cell rect at (40 + c·cw + HX, 10 + r·ch + HY), where cw=(w−60)/30 and ch=(h−50)/30. Give it width cw+0.3 and height ch+0.3 (this hides seams), fill `#4c48f7`, fill-opacity 0.9·v·HK (2 decimals).
   - HX, HY, HK are 0, 0, 1 for the default map (section 9.5 gives other values). HY is in SVG units, so **positive moves down**.
   - Skip any cell that would fall outside the plot rectangle (x < 40, x+cw > w−20, y < 10 or y+ch > h−40). Square cells may cover the plot's rounded corners; that is fine.
5. **Blocked zone** (pH > 4.2 and temperature > 40 °C), the default (screen 6 Phenyl-hexyl and Polar-embedded):
   - In `<defs>`, a `<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">` containing a 4×8 rect at x=0, y=0, filled `rgba(235,71,71,.22)`. All strokes in the map are 1 px unless stated.
   - Rect from (X(4.2), Y(45)), width w−20−X(4.2), height Y(40)−Y(45), fill `url(#hatch)`, stroke `rgba(235,71,71,1)`, dash `4,3`.
   - Text `blocked` at x=w−26, y=Y(45)+16, text-anchor end, 11 px, bold, same red.

   5b. **Labelled zones instead** (screens 3, 4, 4b and the screen 6 C18 view; Rule 1 = pH above 4.2 and temperature above 40, label `Rule 1`; Rule 2 = pH above 6.5 at every temperature (T = 25), label `Rule 2 · C18`, which sits at the bottom of its strip on purpose): same `<defs>` pattern, but no `blocked` zone or text. For each zone (pH above P, temperature above T, label L), in the order Rule 1 then Rule 2:
   - Rect from (X(P), Y(45)), width w−20−X(P), height Y(T)−Y(45), same fill, stroke and dash. Where the two zones overlap, the hatching simply doubles.
   - Text L at x=X(P)+6, y=Y(T)−7, start-anchored, 11 px, bold, same red.
6. **Dots:** circle r=11, stroke-width 2, with the number centred at y+4 (11 px, bold).

   | kind | fill | stroke | number colour |
   |---|---|---|---|
   | run | `#4c48f7` | `#4c48f7` | white |
   | best | `rgba(48,171,48,1)` | same | white |
   | next | `#fff` | `#6900ef`, dashed `3,2` | `#6900ef` |
   | old (earlier run, screen 4b) | `#adb5bd` | `#adb5bd` | white |
7. **Labels** (11 px, `#6c757d`):
   - `pH 2.5` at (40, h−22)
   - `pH 7.5` at (w−20, h−22), anchored end
   - `45 °C` at (34, 20), anchored end
   - `25 °C` at (34, h−42), anchored end
   - `pH (across) · Column temperature (up)` at ((w+20)/2, h−6), anchored middle

### 6.9 Bar chart (screen 7)

- `<svg viewBox="0 0 560 200" width="100%" style="font-family:Open Sans,sans-serif">`
- 8 bars, one per run in the budget, showing the **best resolution so far** after each run: `1.6, 2.1, 2.1, 2.1, 2.1, 2.4, 2.4, 2.4`. Bar i (0-based): x = 22 + 66·i, width 48, height = 60·value, y = 170 − 60·value (rounded to whole numbers), rx 4.
- Fill `#c9c6f7` for i < 5 (starting runs) and `#4c48f7` after (Bayesian round 1).
- Baseline: line (14,171) → (546,171), stroke `#dcdaf5`.
- Labels (11 px, `#6c757d`): `Exp 1` at (20,190); `Exp 8` at (532,190), anchored end.

---

## 7. The single viewer `wireframes.html`

One self-contained file. Each PNG is embedded as a `data:image/png;base64,…` URI, so the file works on its own.

- Title: `Bayesian Card Wireframes`.
- Body: background `#e9ecef`, 14px "Segoe UI", Arial, sans-serif, colour `#212529`.
- Sticky top bar (`nav`):
  - styles: white, padding 10px 16px, bottom border `#ccc`, flex-wrap, gap 6px
  - starts with bold text "Bayesian Method Optimization · wireframes"
  - then one link per screen, labelled `1 · Product Details` … `7 · Narrow & Finish`, pointing to `#s1` … `#s7`
  - link style: padding 5px 10px, radius 4px, background `#f1f3f5`, no underline
  - link text `#212529`; the active link is `#0d6efd` with white text; link 1 is active before any scrolling
  - the nav needs `position:sticky; top:0; z-index:1`
- One `<section id="sN">` per screen: max-width 1920px, centred, margin 16px auto, padding 0 16px, scroll-margin-top 60px. Inside it, an `<h2>` (16px) reading `N. Step name`, then the `<img>` at width 100% with shadow `0 1px 4px rgba(0,0,0,.25)`.
- Small script:
  - on scroll, highlight the link of the last section whose top is above 120 px;
  - ArrowRight / ArrowLeft jump (instant `scrollIntoView()`, not smooth) to the next / previous section, counted from the currently highlighted one.

---

## 8. Final check

- [ ] Sidebar pills have no numbers or icons; the current step is a white pill with dark text; later steps are dimmed to 0.5.
- [ ] The top bar says "Bayesian Method Optimization" after the logo and a 3px white divider.
- [ ] Text-field labels (12px, 600) render bold (700) and dropdown labels (.9rem, 500) render regular (400), because only Open Sans 400/700 is loaded. The two label styles look different side by side; that is correct and matches the real app.
- [ ] The main area background is `rgb(225,227,255)`; cards are white with 1rem corners.
- [ ] Buttons are purple gradient pills, 35px tall, at least 150px wide; Back is on the left.
- [ ] The blocked zone is the top-right corner of the map (pH above 4.2 and temperature above 40 °C), and no run sits inside it.
- [ ] PNGs are 3840 px wide; the viewer opens offline and shows all 7.
- [ ] Every unit is metric and exactly as written here (°C, min, bar, mg).

---

## 9. Interactive prototype (optional, after the static screens match)

Build this only once sections 2–8 pass. It works either as a **Figma prototype** (screens as frames, Present mode) or as an **interactive HTML version**. Do not change any static layout to add it. Keep it frontend-only: nothing is saved or sent anywhere.

**The HTML version lives inside `wireframes.html`:**
- **Tabs:** two tab buttons in the top bar, **Click-through** (the default) and **All screens**. All screens is the section 7 gallery; its step links show only in that mode.
- **The stage:** Click-through shows one screen image at a time, at full width.
- **Real controls on top of the image:** they sit exactly over the image's own boxes, positioned in % of 1920 × screen height, with font sizes scaled by stage width ÷ 1920.
  - **Text fields:** a real `<input>` inset 1 px inside each field box, white background, Open Sans 13 px, left padding 12 px, prefilled with the field's value or placeholder. The focus look is a 4 px `#bfbef5` ring.
  - **Dropdowns:** a white value box inset 1 px that leaves the right 34 px free, so the image's chevron stays visible.
  - **Buttons and sidebar steps:** transparent click areas.
- **Remembered values:** whatever is typed or picked stays when the user leaves a screen and comes back.
- **Hint:** a small grey line on the right of the top bar reads "Steps unlock one at a time · fields take real typing · nothing is saved".

### 9.1 Navigation and transitions

**Steps unlock one at a time** (same rule as section 4.1):
- The user moves forward only with the screen's own forward button: Proceed, Send to Empower, Train Model.
- Any step already reached can be revisited from the sidebar.
- A locked step does nothing in Figma. In HTML it shows a warning toast: "Finish “‹current step›” first" / "Steps unlock one at a time, in order" (amber "!" icon instead of the green ✓).
- **Start new method** (section 9.2, Finish dialog) locks everything again except step 1.

| Trigger | Result | Animation |
|---|---|---|
| **Proceed** (screens 1–3) | next screen | push/slide left, 0.35 s, ease-in-out |
| **Back** (screens 2–7) | previous screen | push/slide right, 0.35 s |
| A sidebar step that is done (or already reached) | that screen | the white "current step" pill **slides** to the new step (Figma: Smart Animate with the pill layer named the same, `nav-active`, on every screen), 0.35 s; in HTML a 0.25 s fade |
| A locked sidebar step | stays put | warning toast (HTML only) |
| Logo or **Home** in the top bar | screen 1 | fade, 0.2 s |

### 9.2 Every other button does something

Toasts appear at the top centre of the screen: a white card 460 × 64 px, 12 px corners, a soft shadow, a green ✓ in a pale-green circle, a bold title (13.6 px) and a grey line under it (12 px). They disappear on their own after 1.8 s.

| Screen | Button | Shows |
|---|---|---|
| 2 | Export Excel | Toast "Downloaded inputs_outputs.xlsx" / "3 inputs and 4 outputs, ready to fill in Excel" |
| 2 | Upload Excel | Toast "Uploaded inputs_outputs.xlsx" / "3 continuous inputs, 1 categorical, 4 outputs read" |
| 3 | Add Rule | Toast "Rule 3 added" / "Pick an input, a condition and a value" |
| 4 | Download Excel | Toast "Downloaded starting_runs.xlsx" / "5 starting runs, Fast Flexible Filling" |
| 4 | Send to Empower | Dialog "Send 5 starting runs to Empower?" with the text "A sequence with the 5 starting runs (pH, column temperature, gradient time, column) is created in Empower. Run it, then upload the export on the Results step." The **Send & continue** button slides left to screen 5; **Close** closes the dialog |
| 5 | Train Model | Overlay "Training the model…" with the line "Fitting a Gaussian-process model to 5 runs (4 inputs, 4 outputs)" and a progress bar (444 × 8 px, purple gradient) that **fills over 1.4 s**. After 1.5 s it fades to screen 6 |
| 6 | Download Excel | Toast "Downloaded next_runs_round1.xlsx" / "3 suggested runs for round 1" |
| 6 | Send to Empower | Dialog "Send 3 suggested runs to Empower?" with the text "Round 1 sequence: Exp 6 and 7 (best guesses) and Exp 8 (explore). In the real tool you upload these results on Results and the loop repeats; this prototype jumps ahead to the final round." **Send & continue** goes to screen 7 |
| 7 | Download Report | Toast "Downloaded method_report.pdf" / "Best method, narrowed ranges and confirmation runs" |
| 7 | Hand off to MODR | Toast "Handed off to MODR" / "Narrowed ranges sent as the starting space for MODR" |
| 7 | Finish | Dialog "Method optimisation complete" with the text "Best method: pH 3.6, 33 °C, 22 min gradient, Phenyl-hexyl. Resolution 2.4 in 16.8 min, confirmed in 3 replicate runs." **Start new method** returns to screen 1 |

Dialogs: the screen dims (black at 35 %), and a white card 540 px wide with 16 px corners sits in the centre. It has the title (19.2 px bold), the body (13 px, grey #495057), then two buttons at the bottom right: **Close** (white pill with a purple border) and the main action (the purple gradient pill).

### 9.3 Fields that type a sample value

Clicking the field gives it the focus look: border `#bfbef5` plus a 4 px `#bfbef5` ring, and a 1 × 16 px dark caret. The sample value then appears one keystroke at a time (0.4 s before the first, 0.12 s between keystrokes), with the caret after the text. After 1 s the ring and caret go and the value stays, in `#212529`.

| Screen | Field | Starts as | Types |
|---|---|---|---|
| 1 | Strength | placeholder "Enter Strength" | `5` → `50` → `50 ` → `50 m` → `50 mg` |
| 2 | Run time, Upper (outputs row 2) | empty | `2` → `20` (min) |

In the HTML version the fields take **real typing** instead of this animation, using the same focus look. The values above are just the suggested samples to try.

**Fake upload** (screen 5, Choose File): clicking changes "No file chosen" to "Uploading results_round0.xlsx…" in grey, with a 3 px purple line along the bottom of the field. After 0.9 s it shows "results_round0.xlsx" in dark text, followed by a green bold "· uploaded".

### 9.4 Dropdowns that open

- **Open list:** clicking the field shows a white list panel 4 px below it, as wide as the field, with a #dee2e6 border, 6 px corners and a soft shadow.
- **Rows:** 34 px tall, text 14.4 px. The selected row has a #ece9ff background and bold purple (#4c48f7) text.
- **Choosing:** clicking a row closes the list and shows that value in the field. Clicking the field again also closes it.

| Screen | Dropdown | Options |
|---|---|---|
| 1 | Market | India (selected) · United States · Europe · Japan |
| 4 | Starting Design | **Fast Flexible Filling** (selected, with a small green "recommended" tag on the right) · Latin hypercube, greyed out (#adb5bd), with a second line in 11 px grey: "Not available: Column is categorical and 2 combinations are blocked". The greyed row does nothing |

In the HTML version **every** dropdown opens. Options are listed by field label, and the field's current value is the selected row:

| Label | Options |
|---|---|
| Market | India · United States · Europe · Japan |
| Vertical | API · Formulation |
| Product | Product A · Product B · Product C |
| Stage | Screening · Optimization · Method Verification · Method Validation |
| Test Name | Assay · Related Substances · Dissolution |
| Instrumentation | HPLC · UPLC · GC |
| CPA | Critical pair resolution · Run time · Tailing factor · Back pressure · Plate count |
| Goal (outputs) | Maximize · Minimize · Must-pass |
| Input (Safe Limits) | pH · Column temperature · Gradient time · Column |
| Condition | is above · is below · is · is not |
| Value (a Column rule) and Column | C18 · Phenyl-hexyl · Polar-embedded |
| Start from Earlier Runs | No · Yes |
| No. of Starting Runs (screens 4 and 4b) | 1 · 2 · 3 · 4 · 5 (5 selected). Picking anything but 5 shows the toast "Starting design set to N runs" (or "1 run") / "The run list and map are regenerated with this number; this prototype keeps the 5-run example" |
| Focus | Balanced · Best only · Explore |

### 9.5 Column pickers that change the chart

Both pickers open a list like section 9.4. Choosing a column swaps the whole card to that column's version, with a 0.25 s cross-fade or Smart Animate.

**Screen 3, Search Area card** (options C18, Phenyl-hexyl, Polar-embedded; default C18):
- **C18:** exactly as in section 6, with both zones.
- **Phenyl-hexyl and Polar-embedded:**
  - remove the Rule 2 zone and its `Rule 2 · C18` label;
  - the note becomes "Showing ‹column›. Only Rule 1 applies here; Rule 2 blocks pH above 6.5 for C18 only."

**Screen 6, Predicted Resolution Map card** (options Phenyl-hexyl, C18, Polar-embedded; default Phenyl-hexyl). All shifts below are in run-map viewBox units:

| Column | Heat (HX, HY, HK in section 6.8) | Zones | Run markers | Caption |
|---|---|---|---|---|
| Phenyl-hexyl | 0, 0, 1 | default `blocked` zone | green best run 2 at (pH 4.1, 29 °C); dashed next run 6 at (3.6, 33 °C) | as in section 6 |
| C18 | −80, +87 (down), 0.85: the peak sits on run 7, its best guess | labelled Rule 1 + Rule 2 · C18 | no green dot; dashed next run **7** at (pH 3.1, 27 °C) | "Darker = higher predicted resolution · dashed = suggested next run for this column" |
| Polar-embedded | +187, −10 (up), 0.6: a weak map; run 8 explores where it knows little | default `blocked` zone | no green dot; dashed next run **8** at (pH 5.2, 31 °C) | same as C18 |

These match the Suggested Next Runs table: run 7 is C18 and run 8 is Polar-embedded.

**In the HTML version:** render these extra screens as images with the same builder, same height as their base screen:
- `03-safe-limits--phenyl-hexyl.png` and `03-safe-limits--polar-embedded.png` (1080);
- `06-model-next-runs--c18.png` and `06-model-next-runs--polar-embedded.png` (1420);
- `04-starting-design--earlier.png` (screen 4b, 1330), which has its own layout and its own measured controls.

Only the picker value, the map and the note change; the layout is identical. The picker swaps the image with a 0.25 s fade and keeps showing the chosen column.

### 9.5b Earlier results: import, check, top up

- On screen 4, choosing **Yes** in Start from Earlier Runs swaps to screen 4b (0.25 s fade). Choosing **No** on 4b swaps back. In Figma, clicking the field toggles between the two frames.
- 4b's own buttons:
  - **Back** → screen 3.
  - **Download Excel** → toast "Downloaded top_up_runs.xlsx" / "2 usable earlier runs + 3 top-up runs".
  - **Send to Empower** → dialog "Send 3 top-up runs to Empower?" with the text "The 2 usable earlier runs are already in the model; only the 3 top-up runs in the gaps need to be run. This prototype then continues with the new-experiment example." **Send & continue** goes to screen 5.
- 4b's file field fakes an upload: "Uploading earlier_runs_2026-10.xlsx…", then "earlier_runs_2026-10.xlsx · 4 runs read".
- Screen 5's file field shows "results_round0.xlsx · uploaded".

### 9.5c Details the HTML version needs

- **Where controls go:** after building the screens, open each page at 1920 px and measure the bounding box (`getBoundingClientRect`) of every input, dropdown (`.dropdown-box`), button and sidebar step. Store those rectangles and place the controls from them in %.
- **Scaling:** every pixel size of an overlay is multiplied by stage width ÷ 1920 (font, padding, ring, list rows). Toasts and dialogs are fixed-size, because they sit on the viewport, not the stage.
- **Fields and dropdowns:**
  - Placeholders use the `placeholder` attribute (grey `rgba(33,37,41,.75)`).
  - The dropdown value box is 14.4 px Open Sans `#212529` with 12.8 px left padding. Clicking anywhere on the field, chevron included, opens the list.
  - Lists have no max height and close on any outside click. List options follow the order shown in each picker, so on screen 6 Phenyl-hexyl comes first.
  - Changing a rule's Input does not change the Value field's type, and the rule fields do not change the map.
- **Stage and transitions:**
  - The stage is full width up to 1920 px, and tall screens scroll with the page. Scroll resets to the top on every screen change.
  - Only the new screen animates, as one image: slide 8 % + fade, 0.35 s ease-in-out for forward and back. Send & continue slides left; Start new method and Train Model end with a 0.25 s fade.
- **Top bar and icons:** Back on screen 1, Projects, Help, Logout, the AA badge and the (i) icons do nothing. Section 9.6's "every button" means the action buttons in the content area.
- **Dimmed steps:** steps already reached stay dimmed in the images even though they can be clicked. That is accepted.
- **Locked toast:** it names the screen currently shown. Amber style: background `#fff4d6`, icon `#8a6200`.
- **Toasts:** 70 px from the top, one at a time (a new one replaces the old), 0.2 s fade in, Open Sans.
- **Dialogs:** the dim covers the viewport, and a click on the dim closes the dialog. Card padding is 24 px 28px 28px; buttons are 150 × 35 with a 16 px gap.
- **Training overlay:** a 500 px card like the dialogs. It plays on every click of Train Model.
- **Starting Design list:** the recommended tag is bold 11 px `#30ab30` on the right, and the greyed row applies in HTML too.
- **Remembered values:** typed and picked values survive image swaps and screen changes. Start new method keeps them but relocks the steps.
- **Arrow keys and clicks:** arrow keys work only in the All screens gallery. Clicks during an animation are fine.
- **Fonts:** embed Open Sans 400/700 as base64 `@font-face` so the file works offline. Adding tabs and the hint line to the gallery's top bar is allowed; "do not change static layout" refers to the screens.
- **Gallery:** shows the 7 screens plus 4b, labelled "4b · Starting Design (earlier results)", right after screen 4. The column versions are not shown in the gallery.

### 9.6 Check

- [ ] Every button on every screen does something (section 9.2), and Back / Proceed / sidebar move between screens with the animations in section 9.1.
- [ ] From screen 1 no later step can be opened from the sidebar; after reaching a step, it and all earlier ones can be revisited.
- [ ] The Train Model bar visibly fills before screen 6 opens.
- [ ] Strength ends as "50 mg" and Run time Upper as "20"; units stay metric.
- [ ] On screen 3, Rule 2 shows only for C18; on screen 6 the dashed marker sits on run 6, 7 or 8 to match the chosen column, and the C18 heat peak sits on run 7.
- [ ] Yes / No in Start from Earlier Runs switches between screens 4 and 4b; 4b's top-up runs avoid both blocked zones and the 2 used earlier runs.

### 9.7 Optional: a staging copy of the Figma prototype

If you also build the Figma file, keep every behaviour from 9.1–9.5b in one data file (frames, toasts, dialogs, loading, buttons, typing, upload, dropdowns, switches, pickers, with the timings above). Build one offline HTML page from it that shows each screen's live HTML page in a 1920-wide iframe inside a 1920 × 1080 "device" (scaled to fit, scrolling for taller screens), draws the overlays in device space at the Figma positions, and plays the same transitions. Check changes there first, then publish to Figma in one batch. Keep a hash of each page and each behaviour from the last publish so the page can list what is still pending.

---

## Appendix A · Logo data URI (white Dr. Reddy's logo, 120 × 30)

Use this string as the `src` of the logo `<img>`.

```
data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjM3IiBoZWlnaHQ9IjUyIiB2aWV3Qm94PSIwIDAgMjM3IDUyIiBmaWxsPSJub25lIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciPgo8cGF0aCBkPSJNMTU3LjU5NiAzNC4zMTk4QzE2MS4wNCAzNS4wMzYzIDE2Mi43NzcgMzcuMTU5MiAxNjIuNzc3IDM5Ljc0NzZDMTYyLjc3NyA0Mi42MTgxIDE2MC41NzggNDUuNTY0MSAxNTUuOTk5IDQ1LjU2NDFDMTUxLjM4MyA0NS41NjQxIDE0OS40MjggNDIuOTA0MyAxNDguODggNDAuODkyNkMxNDguNzk3IDQwLjQ4NDEgMTQ5LjAzMSA0MC4wNjYgMTQ5LjQzNCAzOS45NDg3TDE1Mi40MDYgMzkuMjg1NkMxNTIuNTg5IDM5LjI1NTMgMTUyLjc3NSAzOS4zNzE3IDE1Mi44MjggMzkuNTYyOEMxNTMuMDcgNDAuODIxNyAxNTQuMDg2IDQxLjkwMTcgMTU1Ljk2MyA0MS45MDE3QzE1Ny41MjQgNDEuOTAxNyAxNTguMjc0IDQxLjA3MzUgMTU4LjI3NCA0MC4xMzk5QzE1OC4yNzQgMzkuMzUwNyAxNTcuNzM2IDM4LjcwMTYgMTU2LjM5NCAzOC40MTg2TDE1NC4wODEgMzcuODc1N0MxNTAuNzExIDM3LjEyNCAxNDkuMTg4IDM1LjA3MzkgMTQ5LjE4OCAzMi41OTU3QzE0OS4xODggMjkuNDM0MSAxNTEuOTU0IDI2LjgwOSAxNTUuNzE2IDI2LjgwOUMxNjAuMDU3IDI2LjgwOSAxNjEuODc5IDI5LjI0ODMgMTYyLjQxMSAzMS4xMzY1QzE2Mi40ODUgMzEuNTM2OSAxNjIuMjYyIDMxLjk0MzggMTYxLjg2MyAzMi4wNjgyTDE1OS4zMjkgMzIuNjQ4MUMxNTguODU1IDMyLjc1MTggMTU4LjU4OSAzMi40OTk4IDE1OC40MzcgMzIuMTAxMUMxNTguMDk1IDMxLjI0ODEgMTU3LjMwNyAzMC40MzY3IDE1NS43NSAzMC40MzY3QzE1NC41MTEgMzAuNDM2NyAxNTMuNTE3IDMxLjE5MTcgMTUzLjUxNyAzMi4xOTU2QzE1My41MTcgMzMuMDYxNCAxNTQuMTU0IDMzLjU5OTMgMTU1LjExNCAzMy43ODA5TDE1Ny41OTYgMzQuMzE5OFpNMjE1LjE1IDIzLjg2MzRDMjE1LjE1IDI2LjU4MjYgMjEyLjk2OSAyOC43ODg2IDIxMC4yODQgMjguNzg4NkMyMDcuNTk5IDI4Ljc4ODYgMjA1LjQyMSAyNi41ODI2IDIwNS40MjEgMjMuODYzNEMyMDUuNDIxIDIxLjE0MTYgMjA3LjU5OSAxOC45Mzc4IDIxMC4yODQgMTguOTM3OEMyMTIuOTY5IDE4LjkzNzggMjE1LjE1IDIxLjE0MTYgMjE1LjE1IDIzLjg2MzRaTTIxNC44MzMgMTYuNTY5NUMyMTAuMzIyIDE2LjU2OTUgMjA2LjY1OSAxMi44NjI3IDIwNi42NTkgOC4yODU2QzIwNi42NTkgMy43MDk0OSAyMTAuMzIyIDAgMjE0LjgzMyAwQzIxOS4zNTYgMCAyMjMuMDIzIDMuNzA5NDkgMjIzLjAyMyA4LjI4NTZDMjIzLjAyMyAxMi44NjI3IDIxOS4zNTYgMTYuNTY5NSAyMTQuODMzIDE2LjU2OTVaTTIzMS45MzUgNS42OTU5NEMyMzQuNDAxIDUuNjk1OTQgMjM2LjQwNSA3LjcxOTYzIDIzNi40MDUgMTAuMjI0NUMyMzYuNDA1IDEyLjcyMjUgMjM0LjQwMSAxNC43NSAyMzEuOTM1IDE0Ljc1QzIyOS40NjcgMTQuNzUgMjI3LjQ2MyAxMi43MjI1IDIyNy40NjMgMTAuMjI0NUMyMjcuNDYzIDcuNzE5NjMgMjI5LjQ2NyA1LjY5NTk0IDIzMS45MzUgNS42OTU5NFpNMjI2LjAwNyAxNi4zMjIzQzIzMC43MTggMTYuMzIyMyAyMzQuNTMgMjAuMTgxNCAyMzQuNTMgMjQuOTU0MkMyMzQuNTMgMjkuNzE1NyAyMzAuNzE4IDMzLjU3NTggMjI2LjAwNyAzMy41NzU4QzIyMS4zMDYgMzMuNTc1OCAyMTcuNDkgMjkuNzE1NyAyMTcuNDkgMjQuOTU0MkMyMTcuNDkgMjAuMTgxNCAyMjEuMzA2IDE2LjMyMjMgMjI2LjAwNyAxNi4zMjIzWk0yMDcuMzg2IDQ2Ljg0NTNDMjA4LjYwOCA0Ni44NDUzIDIwOS41OTggNDcuODQ5NCAyMDkuNTk4IDQ5LjA4ODNDMjA5LjU5OCA1MC4zMjYyIDIwOC42MDggNTEuMzI3OCAyMDcuMzg2IDUxLjMyNzhDMjA2LjE2MiA1MS4zMjc4IDIwNS4xNzEgNTAuMzI2MiAyMDUuMTcxIDQ5LjA4ODNDMjA1LjE3MSA0Ny44NDk0IDIwNi4xNjIgNDYuODQ1MyAyMDcuMzg2IDQ2Ljg0NTNaTTIxMy44MDIgMzIuMTEwMkMyMTcuMzM5IDMyLjExMDIgMjIwLjIxNSAzNS4wMTYgMjIwLjIxNSAzOC42MDY2QzIyMC4yMTUgNDIuMTkwNCAyMTcuMzM5IDQ1LjEwMDggMjEzLjgwMiA0NS4xMDA4QzIxMC4yNTUgNDUuMTAwOCAyMDcuMzg1IDQyLjE5MDQgMjA3LjM4NSAzOC42MDY2QzIwNy4zODUgMzUuMDE2IDIxMC4yNTUgMzIuMTEwMiAyMTMuODAyIDMyLjExMDJaTTIwMy4wMTEgNTAuNTMyMlYxNC45NDc1QzIwMi44ODcgOS41MTAyMyAxOTkuNjQ3IDQuODUzNzUgMTk1LjAyOCAyLjczNEMxOTMuNDk1IDIuMDYwODcgMTkxLjgzOSAxLjYyODY4IDE5MC4xMTggMS41MzYwMUMxODEuNTkxIDEuMDc4OTggMTc1LjAwNSA2LjE4NTUzIDE3My4yNDcgMTMuMDc3QzE3Mi4xMDQgMTcuMjczOSAxNzIuOTg4IDIyLjMxODIgMTc1Ljg0MiAyNi41NTcyQzE3OS4zNDMgMzEuNzYyNiAxOTMuNzQxIDQ1LjU2MzMgMjAwLjY5MSA1MS43MTIyQzIwMC45MzIgNTEuODkwMiAyMDEuMjI1IDUyIDIwMS41NDggNTJDMjAyLjM1MiA1MiAyMDMuMDAxIDUxLjM0NDYgMjAzLjAxMSA1MC41MzIyWk0yMDAuMDA4IDM0LjE5MjhDMjAwLjAwOCAzNS42MzQ1IDE5OC44NTQgMzYuODA3MSAxOTcuNDI5IDM2LjgwNzFDMTk2IDM2LjgwNzEgMTk0Ljg0NyAzNS42MzQ1IDE5NC44NDcgMzQuMTkyOEMxOTQuODQ3IDMyLjc1MjEgMTk2IDMxLjU4IDE5Ny40MjkgMzEuNThDMTk4Ljg1NCAzMS41OCAyMDAuMDA4IDMyLjc1MjEgMjAwLjAwOCAzNC4xOTI4Wk0xNTAuNTM4IDIyLjg2MzVDMTUwLjM5OSAyMy4xNzY3IDE0Ny45IDI4LjE3OTUgMTQ3LjkgMjguMTc5NUMxNDcuODE3IDI4LjMzNTggMTQ3LjYzNSAyOC40NDczIDE0Ny40ODQgMjguNDQ3M0gxNDUuOTA3QzE0NS43NDQgMjguNDQ3MyAxNDUuNjEzIDI4LjMxNDkgMTQ1LjYxMyAyOC4xNDk3QzE0NS42MTMgMjguMTI0MyAxNDUuNjE3IDI4LjA5ODcgMTQ1LjYyMyAyOC4wNzQ3TDE0Ny4xOTkgMjQuNTA0NEMxNDUuOTQ3IDI0LjE4OTMgMTQ1LjAwOCAyMy4wNDYxIDE0NS4wMDggMjEuNjg1NEMxNDUuMDA4IDIwLjA4NjEgMTQ2LjMwNSAxOC43NzIzIDE0Ny44ODQgMTguNzcyM0MxNDkuNDk2IDE4Ljc3MjMgMTUwLjc5MiAyMC4wODYxIDE1MC43OTIgMjEuNjg1NEMxNTAuNzkyIDIyLjI0MDEgMTUwLjY3NyAyMi41NDkzIDE1MC41MzkgMjIuODYzNUgxNTAuNTM4Wk05Mi4yNjcgNDEuMTgwNkM4OS43Nzc2IDQxLjE4MDYgODcuOTM0NyAzOS4zMTE4IDg3LjkzNDcgMzYuMTUxOUM4Ny45MzQ3IDMyLjk4OTQgODkuODUxMyAzMS4xOTA3IDkyLjI2NyAzMS4xOTA3Qzk0LjY3OTIgMzEuMTkwNyA5Ni41NiAzMi45NTI1IDk2LjU2IDM2LjExNUM5Ni41NiAzOS4zMTE4IDk0LjY3OTIgNDEuMTgwNiA5Mi4yNjcgNDEuMTgwNlpNOTYuNDY2MyAyOS4wNjg4Qzk1Ljk0OTIgMjguMTM3MSA5NC41MyAyNi45MTQzIDkxLjU1NTcgMjYuOTE0M0M4Ni42MjI2IDI2LjkxNDMgODMuMTgxOCAzMC45Nzc4IDgzLjE4MTggMzYuMTUxOUM4My4xODE4IDQxLjUwNDIgODYuNzI2MSA0NS40NTcxIDkxLjY5ODMgNDUuNDU3MUM5NC4wMzkzIDQ1LjQ1NzEgOTUuODEyNyA0NC4zNzc5IDk2LjU5MzEgNDIuOTc4NEM5Ni41OTc4IDQzLjU1ODkgOTYuNjcxNyA0NC40MzE4IDk2LjcyNDggNDQuNzMwMUM5Ni43NTE1IDQ0Ljg4MzEgOTYuOTc4MyA0NS4wMjk5IDk3LjE1NTEgNDUuMDI5OUgxMDAuMzE1QzEwMC43NjEgNDUuMDI5OSAxMDEuMTIyIDQ0LjY2MSAxMDEuMTIyIDQ0LjIxMzhWMTkuODI1MkMxMDEuMTIyIDE5LjM3NCAxMDAuNzYxIDE5LjAwOTMgMTAwLjMxNSAxOS4wMDkzSDk3LjI3M0M5Ni44Mjg0IDE5LjAwOTMgOTYuNDY2MyAxOS4zNzQgOTYuNDY2MyAxOS44MjUyVjI5LjA2ODhaTTExMy4yNjEgNDEuMTgwNkMxMTAuNzcxIDQxLjE4MDYgMTA4LjkyOCAzOS4zMTE4IDEwOC45MjggMzYuMTUxOUMxMDguOTI4IDMyLjk4OTQgMTEwLjg0NSAzMS4xOTA3IDExMy4yNjEgMzEuMTkwN0MxMTUuNjcyIDMxLjE5MDcgMTE3LjU1NCAzMi45NTI1IDExNy41NTQgMzYuMTE1QzExNy41NTQgMzkuMzExOCAxMTUuNjcyIDQxLjE4MDYgMTEzLjI2MSA0MS4xODA2Wk0xMTcuNDYgMjkuMDY4OEMxMTYuOTQzIDI4LjEzNzEgMTE1LjUyMyAyNi45MTQzIDExMi41NSAyNi45MTQzQzEwNy42MTcgMjYuOTE0MyAxMDQuMTc1IDMwLjk3NzggMTA0LjE3NSAzNi4xNTE5QzEwNC4xNzUgNDEuNTA0MiAxMDcuNzIgNDUuNDU3MSAxMTIuNjkxIDQ1LjQ1NzFDMTE1LjAzMyA0NS40NTcxIDExNi44MDYgNDQuMzc3OSAxMTcuNTg2IDQyLjk3ODRDMTE3LjU5MSA0My41NTg5IDExNy42NjUgNDQuNDMxOCAxMTcuNzE4IDQ0LjczMDFDMTE3Ljc0NSA0NC44ODMxIDExNy45NzEgNDUuMDI5OSAxMTguMTQ5IDQ1LjAyOTlIMTIxLjMwOEMxMjEuNzUzIDQ1LjAyOTkgMTIyLjExNSA0NC42NjEgMTIyLjExNSA0NC4yMTM4VjE5LjgyNTJDMTIyLjExNSAxOS4zNzQgMTIxLjc1MyAxOS4wMDkzIDEyMS4zMDggMTkuMDA5M0gxMTguMjY3QzExNy44MjIgMTkuMDA5MyAxMTcuNDYgMTkuMzc0IDExNy40NiAxOS44MjUyVjI5LjA2ODhaTTY4LjA0NTkgMzQuMTczNEM2OC4xNTM1IDMyLjU1NDUgNjkuNSAzMC42ODg2IDcxLjk0ODQgMzAuNjg4NkM3NC42NDY2IDMwLjY4ODYgNzUuNzgyMyAzMi40MTI2IDc1Ljg1MjkgMzQuMTczNEg2OC4wNDU5Wk03MS44Nzc4IDI2LjgwODFDNjcuNDA2MiAyNi44MDgxIDYzLjI5MjYgMzAuNDcxIDYzLjI5MjYgMzYuMTE1QzYzLjI5MjYgNDIuMDc5MyA2Ny41MTI4IDQ1LjU2NDEgNzIuMzAzMiA0NS41NjQxQzc2LjMwNjUgNDUuNTY0MSA3OC45NTY3IDQzLjM1MDkgODAuMDIwMSA0MC41ODEyQzgwLjEzNzQgNDAuMjU2NyA3OS45NyAzOS45MDkgNzkuNjUgMzkuNzkwNUw3Ni45MjM1IDM4Ljk1NjVDNzYuNjMyNSAzOC44OTc1IDc2LjI1MDMgMzguOTgzNyA3Ni4wODA2IDM5LjMyNTNDNzUuNDQwOSA0MC42MDU2IDc0LjI3NTcgNDEuNDY4NSA3Mi4zMzk5IDQxLjQ2ODVDNjkuOTk4MyA0MS40Njg1IDY4LjA0NTkgMzkuNzgwNiA2Ny45Mzg5IDM3LjQ0NDhINzkuNjg1N0M4MC4xMjQ1IDM3LjQ0NDggODAuNDU4OSAzNy4wODk1IDgwLjQ4MjIgMzYuNjQwNkM4MC40OTMyIDM2LjQyNzQgODAuNTAyMiAzNi4yMDM0IDgwLjUwMjIgMzUuOTY4MUM4MC41MDIyIDMwLjI5MTYgNzcuMjczIDI2LjgwODEgNzEuODc3OCAyNi44MDgxWk0xNDMuMjA2IDI4LjE1NTZMMTMyLjk0MSA1MS4yMzA3QzEzMi43MDIgNTEuNjU0OCAxMzIuMTg0IDUyIDEzMS43NTQgNTJIMTI4LjM1OEMxMjcuOTE3IDUyIDEyNy43NTMgNTEuNjM4NSAxMjcuOTYxIDUxLjE4NDFMMTMxLjcxMiA0Mi43OTg1TDEyNC42ODcgMjguMTY1MkMxMjQuNDM0IDI3LjcxNDggMTI0LjU5OSAyNy4zNDY5IDEyNS4wMzkgMjcuMzQ2OUgxMjguNjg4QzEyOS4xMzIgMjcuMzQ2OSAxMjkuNjk2IDI3LjcxNDggMTI5Ljk0NyAyOC4xNjAyTDEzNC4yMzEgMzcuNjk3NkwxMzguMTg5IDI4LjE1ODNDMTM4LjQzOCAyNy43MTQ4IDEzOS4wMDMgMjcuMzQ5MiAxMzkuNDQgMjcuMzQ2SDE0Mi44NTlDMTQzLjI5NiAyNy4zNDYgMTQzLjQxNyAyNy42ODk2IDE0My4yMDYgMjguMTU1NlpNMzIuNjEyOSAyNy4yMDVDMzMuMDAzNSAyNy4yMDUgMzMuMzU3MSAyNy4yMzg1IDMzLjcxMjkgMjcuMjczNlYzMi4wODc5QzMzLjE4MDIgMzEuOTc5NSAzMi43MTczIDMxLjk0NDQgMzIuMjkyNyAzMS45NDQ0QzI5Ljg4MTQgMzEuOTQ0NCAyNy43ODUgMzMuMTMyIDI3Ljc4NSAzNi45NDA2VjQ0LjIxODJDMjcuNzc4NyA0NC42NjI5IDI3LjQxOTggNDUuMDI4NiAyNi45Nzk2IDQ1LjAyODZIMjMuODcxNEMyMy40MzA3IDQ1LjAyODYgMjMuMDcyMyA0NC42NjI5IDIzLjA2NTYgNDQuMjE4MlYyOC4xMzg1QzIzLjA3OTggMjcuNzAzNiAyMy40Mzc1IDI3LjM0NjYgMjMuODcxNCAyNy4zNDY2SDI2Ljg4NzZDMjcuMzA2NCAyNy4zNzM5IDI3LjY0MDggMjcuNzIzMSAyNy42NDA4IDI4LjE1NDhWMjkuOTY5NUMyOC43MDgzIDI3LjYzMzYgMzEuMTIzNSAyNy4yMDQ3IDMyLjYxMjkgMjcuMjA0N1YyNy4yMDVaTTUzLjI0NTkgMzAuOTQyNkg0OS4yNjkyVjIzLjg1OTlINTMuMjQ1OUM1NS43Mjk0IDIzLjg1OTkgNTcuMTg0OCAyNS4yNjEyIDU3LjE4NDggMjcuNDE4OEM1Ny4xODQ4IDI5LjUwNjggNTUuNzI5NCAzMC45NDI2IDUzLjI0NTkgMzAuOTQyNlpNNTYuODI4NiAzNC42MDMzQzYwLjEyNzQgMzMuNjM2MyA2Mi4xOTA0IDMwLjk0MjYgNjIuMTkwNCAyNy4zODYzQzYyLjE5MDQgMjIuOTU5OCA1OS4wNjc5IDE5LjU1MDkgNTQuMTY2NyAxOS41NTA5SDQ1LjE0MjhDNDQuNjk3MyAxOS41NTA5IDQ0LjMzNjUgMTkuOTE5NyA0NC4zMzY1IDIwLjM2NzJWNDQuMjEzOEM0NC4zMzY1IDQ0LjY2NSA0NC42OTczIDQ1LjAyOTkgNDUuMTQyOCA0NS4wMjk5SDQ4LjQ2M0M0OC45MDY4IDQ1LjAyOTkgNDkuMjY5MiA0NC42NiA0OS4yNjkyIDQ0LjIxMzhWMzUuMjE4MUg1MS44MjM4TDU2LjM2MjQgNDQuMjEzOEM1Ni41OTExIDQ0LjY2NSA1Ny4xMzg5IDQ1LjAyOTkgNTcuNTgzNSA0NS4wMjk5SDYxLjQwNDJDNjEuODQzOSA0NS4wMjk5IDYyLjAyNjEgNDQuNjYgNjEuODAyMyA0NC4yMTM4TDU2LjgyODYgMzQuNjAzM1pNMzYuMDEzOSAzOC43MzQ5QzM3LjgyNTEgMzguNzM0OSAzOS4yOCA0MC4yMDk2IDM5LjI4IDQyLjAwNzRDMzkuMjggNDMuODAyMSAzNy44MjUxIDQ1LjI3OSAzNi4wMTM5IDQ1LjI3OUMzNC4yMzkyIDQ1LjI3OSAzMi43ODU3IDQzLjgwMjEgMzIuNzg1NyA0Mi4wMDc0QzMyLjc4NTcgNDAuMjA5NiAzNC4yMzkyIDM4LjczNDkgMzYuMDEzOSAzOC43MzQ5Wk03LjM2MDEyIDQwLjQzNDNINC44OTY1NVYyNC4xNTA0SDcuMzk5MzRDMTEuNTE0NyAyNC4xNTA0IDE0LjkyMjUgMjYuNzc0MSAxNC45MjI1IDMyLjMwNjRDMTQuOTIyNSAzNy44NDQgMTEuNDgwNyA0MC40MzQzIDcuMzYwMTIgNDAuNDM0M1pNNy41NzI1OSAxOS41NDcySDAuODA3MTczQzAuMzY3NzU5IDE5LjU0NzIgMCAxOS45MTgzIDAgMjAuMzY0VjQ0LjIxM0MwIDQ0LjY2NSAwLjM2Nzc1OSA0NS4wMjg5IDAuODA3MTczIDQ1LjAyODlINy41MzY4MkMxNC43MDkgNDUuMDI4OSAyMC4wMDE3IDQwLjM2MDIgMjAuMDAxNyAzMi4zMDY0QzIwLjAwMTcgMjQuMjU3MSAxNC43NDU2IDE5LjU0NzIgNy41NzI1OSAxOS41NDcyWiIgZmlsbD0id2hpdGUiLz4KPC9zdmc+Cg==
```
