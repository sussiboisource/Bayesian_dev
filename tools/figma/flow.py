"""Prototype behaviour of the Figma file, as data: one source for the HTML staging copy (build_preview.py) and for
the next Figma batch. Every number here is the one the Figma call scripts used (interact_1/2/3/4, batch3_B/C).
Edit here, check it in wireframes-aap/figma-preview.html, then publish the pending items to Figma in one batch.
made by Akshay Agrawal, intern at DRL :)
"""
STEPS = ['Product Details', 'Inputs & Outputs', 'Safe Limits', 'Starting Design', 'Results', 'Model & Next Runs', 'Narrow & Finish']

# Figma transitions: (type, direction, seconds, easing)
T = {'fade': ('DISSOLVE', None, 0.2, 'EASE_OUT'), 'left': ('PUSH', 'LEFT', 0.35, 'EASE_IN_AND_OUT'),
     'right': ('PUSH', 'RIGHT', 0.35, 'EASE_IN_AND_OUT'), 'smart': ('SMART_ANIMATE', None, 0.35, 'EASE_IN_AND_OUT')}

# frames: key, name, page in wireframes-aap/_src, height (px at 1920 wide), Figma node (None = not built yet), sidebar step.
# reached = furthest step already visited when the loop is back on an earlier step; side = sidebar targets that differ.
FRAMES = [
    {'k': '0', 'name': '0 · Experiments', 'src': '00-experiments', 'h': 1080, 'fig': None, 'step': -1},
    {'k': '1', 'name': '1 · Product Details', 'src': '01-product-details', 'h': 1080, 'fig': '1:3', 'step': 0},
    {'k': '2', 'name': '2 · Inputs & Outputs', 'src': '02-inputs-outputs', 'h': 1330, 'fig': '1:4', 'step': 1},
    {'k': '3', 'name': '3 · Safe Limits', 'src': '03-safe-limits', 'h': 1080, 'fig': '1:5', 'step': 2},
    {'k': '4', 'name': '4 · Starting Design', 'src': '04-starting-design', 'h': 1180, 'fig': '1:6', 'step': 3},
    {'k': '4b', 'name': '4b · Starting Design (earlier results)', 'src': '04-starting-design--earlier', 'h': 1430, 'fig': '26:691', 'step': 3},
    {'k': '4h', 'name': '4 · Starting Design · Help (LHS vs FFF)', 'src': '04-starting-design--help', 'h': 1180, 'fig': None, 'step': 3},
    {'k': '4bh', 'name': '4b · Starting Design · Help (LHS vs FFF)', 'src': '04-starting-design--earlier-help', 'h': 1430, 'fig': None, 'step': 3},
    {'k': '5w', 'name': '5 · Results, round 0 (waiting for the lab)', 'src': '05-results--waiting', 'h': 1080, 'fig': None, 'step': 4},
    {'k': '5', 'name': '5 · Results, round 0', 'src': '05-results', 'h': 1080, 'fig': '1:7', 'step': 4},
    {'k': '5c', 'name': '5c · Results (runs that need a decision)', 'src': '05-results--check', 'h': 1080, 'fig': None, 'step': 4},
    {'k': '6', 'name': '6 · Model & Next Runs, round 1', 'src': '06-model-next-runs', 'h': 1420, 'fig': '1:8', 'step': 5},
    {'k': '5r1w', 'name': '5 · Results, round 1 (waiting for the lab)', 'src': '05-results--round1-waiting', 'h': 1080, 'fig': None, 'step': 4, 'reached': 5},
    {'k': '5r1', 'name': '5 · Results, round 1', 'src': '05-results--round1', 'h': 1080, 'fig': None, 'step': 4, 'reached': 5},
    {'k': '7', 'name': '7 · Narrow & Finish', 'src': '07-narrow-finish', 'h': 1080, 'fig': '1:9', 'step': 6, 'side': {'4': '5r1'}},
    {'k': '7b', 'name': '7b · Finish (budget used, target not met)', 'src': '07-narrow-finish--not-met', 'h': 1200, 'fig': None, 'step': 6, 'side': {'4': '5r1'}},
]
START = '0'
SIDE = {'0': '1', '1': '2', '2': '3', '3': '4', '4': '5', '5': '6', '6': '7'}   # sidebar step -> frame
EXTRA_PAGES = ['03-safe-limits--phenyl-hexyl', '03-safe-limits--polar-embedded', '06-model-next-runs--c18', '06-model-next-runs--polar-embedded']

# overlays (Figma section 13:170). Toasts close after 1.8 s.
TOASTS = {
    'export': ('Downloaded inputs_outputs.xlsx', '3 inputs and 4 outputs, ready to fill in Excel'),
    'upload': ('Uploaded inputs_outputs.xlsx', '3 continuous inputs, 1 categorical, 4 outputs read'),
    'rule': ('Rule 3 added', 'Pick an input, a condition and a value'),
    'dl_start': ('Downloaded starting_runs.xlsx', '5 starting runs, Fast Flexible Filling'),
    'dl_topup': ('Downloaded top_up_runs.xlsx', '2 usable earlier runs + 3 top-up runs'),
    'dl_next': ('Downloaded next_runs_round1.xlsx', '3 suggested runs for round 1'),
    'own_run': ('Exp 9 added', 'Type your own settings; they are checked against the limits'),
    'report': ('Downloaded method_report.pdf', 'Best run, every run and every decision'),
    'modr': ('Handed off to MODR', 'Narrowed ranges sent as the starting space for MODR'),
}
DIALOGS = {   # title, body, primary button, frame it goes to (Close just closes)
    'empower_start': ('Send 5 starting runs to Empower?', 'A sequence with the 5 starting runs (pH, column temperature, gradient time, column) is created in Empower. Run it, then upload the export on the Results step.', 'Send & continue', '5w'),
    'empower_topup': ('Send 3 top-up runs to Empower?', 'The 2 usable earlier runs are already in the model; only the 3 top-up runs in the gaps need to be run. This prototype then continues with the new-experiment example.', 'Send & continue', '5w'),
    'empower_next': ('Send 3 suggested runs to Empower?', 'Round 1 sequence: Exp 6 and 7 (best guesses) and Exp 8 (explore). Run them, then upload the results on the Results step. The loop repeats, one round at a time, until the target is met or the run budget is used.', 'Send & continue', '5r1w'),
    'finish': ('Method optimisation complete', 'Best method: pH 3.6, 33 °C, 22 min gradient, Phenyl-hexyl. Resolution 2.4 in 16.8 min, confirmed in 3 replicate runs.', 'Start new method', '1'),
    'finish_not_met': ('Close without reaching the target?', 'The best run so far (Exp 5, resolution 1.8) and all 8 runs stay in the report. You can open this experiment again from Projects and add runs later.', 'Close experiment', '0'),
}
LOADING = {'title': 'Training the model…', 'sub': 'Fitting a Gaussian-process model to 5 runs (4 inputs, 4 outputs)',
           'w0': 24, 'w1': 444, 'delay': 0.05, 'fill': 1.4, 'hold': 1.5, 'to': '6'}

# buttons by frame: label -> ['nav', frame, transition] | ['toast', key] | ['dialog', key] | ['loading']
BUTTONS = {
    '0': {'New Experiment': ['nav', '1', 'left'], 'Upload Results': ['nav', '5r1w', 'left'], 'Check Results': ['nav', '5c', 'left'],
          'Decide Next Step': ['nav', '7b', 'left'], 'View Result': ['nav', '7', 'left']},
    '1': {'Back': ['nav', '0', 'right'], 'Proceed': ['nav', '2', 'left']},
    '2': {'Back': ['nav', '1', 'right'], 'Proceed': ['nav', '3', 'left'], 'Export Excel': ['toast', 'export'], 'Upload Excel': ['toast', 'upload']},
    '3': {'Back': ['nav', '2', 'right'], 'Proceed': ['nav', '4', 'left'], 'Add Rule': ['toast', 'rule']},
    '4': {'Back': ['nav', '3', 'right'], 'Help': ['nav', '4h', 'fade'], 'Download Excel': ['toast', 'dl_start'], 'Send to Empower': ['dialog', 'empower_start']},
    '4h': {'Close': ['nav', '4', 'fade']}, '4bh': {'Close': ['nav', '4b', 'fade']},
    '4b': {'Back': ['nav', '3', 'right'], 'Help': ['nav', '4bh', 'fade'], 'Download Excel': ['toast', 'dl_topup'], 'Send to Empower': ['dialog', 'empower_topup']},
    '5w': {'Back': ['nav', '4', 'right']},                                   # Train Model stays disabled until the results are uploaded
    '5': {'Back': ['nav', '4', 'right'], 'Train Model': ['loading']},
    '5c': {'Back': ['nav', '0', 'right'], 'Train Model': ['loading']},
    '6': {'Back': ['nav', '5', 'right'], 'Add My Own Run': ['toast', 'own_run'], 'Download Excel': ['toast', 'dl_next'], 'Send to Empower': ['dialog', 'empower_next']},
    '5r1w': {'Back': ['nav', '6', 'right']},
    '5r1': {'Back': ['nav', '6', 'right'], 'Proceed': ['nav', '7', 'left']},
    '7': {'Back': ['nav', '5r1', 'right'], 'Download Report': ['toast', 'report'], 'Hand off to MODR': ['toast', 'modr'], 'Finish': ['dialog', 'finish']},
    '7b': {'Back': ['nav', '5r1', 'right'], 'Add Runs': ['nav', '6', 'fade'], 'Edit Inputs': ['nav', '2', 'fade'], 'Edit Goal': ['nav', '2', 'fade'],
           'Download Report': ['toast', 'report'], 'Finish': ['dialog', 'finish_not_met']},
}
TOPBAR = {'Home': ['nav', '1', 'fade'], 'Projects': ['nav', '0', 'fade']}   # every frame; the logo acts as Home
SIDEBAR = 'done and reached steps -> smart; current and not-yet-reached steps dimmed 50 % and not clickable'

# interactive components (Figma section 14:170 / 15:182)
TYPING = [   # click -> focus (0.4 s) -> one variant per keystroke (0.12 s, last held 1.0 s) -> done; click done -> again
    {'frame': '1', 'placeholder': 'Enter Strength', 'steps': ['5', '50', '50 ', '50 m', '50 mg']},
    {'frame': '2', 'row': 'Run time', 'label': 'Upper', 'steps': ['2', '20']},
]
UPLOADS = [   # empty file field: click -> uploading (wait) -> file shown -> same step with the results filled in (dissolve)
    {'frame': '5w', 'file': 'results_round0.xlsx', 'wait': 0.9, 'go': '5'},
    {'frame': '5r1w', 'file': 'results_round1.xlsx', 'wait': 0.9, 'go': '5r1'},
]
DROPDOWNS = [   # click opens the list (smart animate 0.18 s); an option closes it with that value
    {'frame': '1', 'label': 'Market', 'options': ['India', 'United States', 'Europe', 'Japan']},
    {'frame': '2', 'label': 'Goal', 'options': ['Maximize', 'Minimize', 'Target', 'Must-pass']},   # first output row
    {'frame': '4', 'label': 'Starting Design', 'options': [{'v': 'Fast Flexible Filling', 'tag': 'recommended'},
     {'v': 'Latin hypercube', 'disabled': True, 'note': 'Not available: Column is categorical and 2 combinations are blocked'}]},
    {'frame': '4', 'label': 'No. of Starting Runs', 'options': ['1', '2', '3', '4', '5']},
    {'frame': '4b', 'label': 'No. of Starting Runs', 'options': ['1', '2', '3', '4', '5']},
    {'frame': '4', 'label': 'Runs per Round', 'options': ['1', '2', '3']},
    {'frame': '4b', 'label': 'Runs per Round', 'options': ['1', '2', '3']},
]
SWITCHES = [   # field that jumps to another frame instead of opening a list
    {'frame': '4', 'label': 'Start from Earlier Runs', 'go': ['nav', '4b', 'fade']},
    {'frame': '4b', 'label': 'Start from Earlier Runs', 'go': ['nav', '4', 'fade']},
]
PICKERS = [   # the card's Column dropdown swaps the card for the same card measured on another page (smart animate 0.25 s)
    {'frame': '3', 'card': 'Search Area', 'pages': {'C18': '03-safe-limits', 'Phenyl-hexyl': '03-safe-limits--phenyl-hexyl', 'Polar-embedded': '03-safe-limits--polar-embedded'}},
    {'frame': '6', 'card': 'Predicted Resolution Map', 'pages': {'Phenyl-hexyl': '06-model-next-runs', 'C18': '06-model-next-runs--c18', 'Polar-embedded': '06-model-next-runs--polar-embedded'}},
]


def items():
    """Every behaviour as (id, value); build_preview.py compares these with what was last published to Figma."""
    out = [('frame:' + f['k'], {x: f[x] for x in ('k', 'src', 'h', 'fig', 'step', 'reached', 'side') if x in f}) for f in FRAMES]   # the name is only a label
    out += [('toast:' + k, v) for k, v in TOASTS.items()] + [('dialog:' + k, v) for k, v in DIALOGS.items()] + [('loading', LOADING)]
    out += [('button:%s:%s' % (f, lab), a) for f, d in BUTTONS.items() for lab, a in d.items()] + [('topbar', TOPBAR), ('sidebar', [SIDEBAR, SIDE])]
    out += [('typing:%s:%s' % (t['frame'], t.get('placeholder') or t['label']), t) for t in TYPING] + [('upload:' + u['frame'], u) for u in UPLOADS]
    out += [('dropdown:%s:%s' % (d['frame'], d['label']), d) for d in DROPDOWNS] + [('switch:%s:%s' % (s['frame'], s['label']), s) for s in SWITCHES]
    out += [('picker:%s:%s' % (p['frame'], p['card']), p) for p in PICKERS]
    return out
