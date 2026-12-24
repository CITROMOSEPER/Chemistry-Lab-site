"""The clips (imported by clips.py): the home page's, and each tutorial step done in the real app with a visible cursor.
A clip is a setup (JavaScript run in the app first, with the helpers of clips.js as H, not recorded) and the actions
(recorded), using clips.Clip as c.

Coordinates are those of a 1024 × 640 window; c.at(x, y) is a place on the board in grid steps (1 cm). Parts are found by
name (B1), by the id a scene gave them, or as type:n ('bar:2', the second bar)."""

CLIPS = {}


def clip(name, setup='', quality=None, fps=None, start=None):
    def add(fn):
        fn.setup, fn.quality, fn.fps, fn.start = setup, quality, fps, start
        CLIPS[name] = fn
        return fn
    return add


PART = '#parts .part[data-type="{}"]'                          # a part's button in the dock
BLANK = "await H.custom('Untitled', [H.part('bench', 0, 6, { w: 40 })]);\n"


def view(x0, y0, x1, y1):
    """The board shown from here to there, before the clip begins."""
    return f'await H.fly([{x0}, {y0}, {x1}, {y1}], 0);\n'


def row(label):
    return f'CLIP.row({label!r})'


def hold(c, ref, x, y, ms):
    """Takes hold of a vessel by its middle, holds it with that at (x, y) on the board for so long, and lets go."""
    a = c.part(ref); c.move(a, 600); c.page.mouse.down(); c.wait(120)
    b = c.at(x, y); c._glide(a[0], b[1], 600); c._glide(*b, 600); c.wait(ms); c.page.mouse.up(); c.wait(500)


# ---- The home page ----------------------------------------------------------------------------------
# Lye drips into acid until the indicator turns; the camera goes over to a beaker, a bottle is poured into it and golden lead iodide comes
# out; and it flies back while everything is put back to the start, so the end meets the beginning.
LEFT = "[-15, -49, 21, 5]"
RIGHT = "[25, -30, 65, 5]"
SHOW = """
await H.custom('See what happens', [
  H.part('bench', 24, 0, { w: 92 }), H.part('stand', -11, 0, { h: 48, a: 36, arm: 11 }),
  H.part('burette', 0, -15.5, { open: true, rate: 100, stop: 13.4, ...H.has(50, 'naoh 0.1') }), H.part('beaker', 0, 0, { size: '100', ...H.has(40, 'hcl 0.032', 'pp 5') }),
  H.line('phmeter', 12.5, -22, 1.9, -0.6),
  H.part('beaker', 38, 0, { size: '250', ...H.has(110, 'pbno 0.03') }, { id: 'pb' }), H.part('bottle', 54, 0, { size: '100', ...H.has(75, 'ki 0.09') }, { id: 'ki' }),
], { panel: false, graph: false, run: false });
"""


@clip('hero', quality=48, fps=12, start=(790, 37), setup=SHOW + "await H.fly(" + LEFT + ", 0);\nH.quiet();\n")
def _(c):
    c.js('CLIP.hide()')
    c.wait(400); c.js('H.A().setRunning(true)'); c.wait(9200)
    c.js("await H.fly(" + RIGHT + ", 1700)")
    hold(c, 'ki', 44.2, -14.5, 3600)
    c.move(c.at(62, -28), 300); c.key('Escape'); c.js('CLIP.hide()'); c.wait(1500)
    c.js("H.A().setRunning(false); await H.fly(" + LEFT + ", 1700)")
    c.js("H.A().resetSim(); H.quiet()"); c.wait(300)


# ---- Getting started --------------------------------------------------------------------------------
@clip('start-examples', "await H.example('Heat of neutralization', { graph: false });\n")
def _(c):
    c.menu('examples')
    c.wait(900)
    c.move((512, 420), 400); c.wheel(0, 420); c.wait(900); c.wheel(0, -420); c.wait(700)
    c.tap(c.el("[...document.querySelectorAll('#ex-grid .g-tile')].find((e) => /cabbage/i.test(e.textContent)).querySelector('.g-icon')"), 700, after=2200)


@clip('start-parts', "await H.custom('Untitled', []);\n" + view(-14, -20, 22, 8))
def _(c):
    for t, x, y in (('bench', 4, 3), ('beaker', -2, 2.6), ('plate', 14, 2.6), ('flask', 14, -2)):
        c.js(f"H.dock({t!r})"); c.wait(150)
        c.tap(PART.format(t), 600, after=250); c.tap(c.at(x, y), 600, after=350); c.key('Escape'); c.wait(250)
    c.wait(800)


@clip('start-mix', "await H.custom('Untitled', [H.part('bench', 4, 6, { w: 40 }), H.part('beaker', 4, 6, H.has(120), { id: 'b' })], { panel: true });\n" + view(-30, -14, 26, 12))
def _(c):
    c.tap(c.part('b'), 600, after=700)
    c.tap('#insp .mixadd', 700, after=600)
    c.type('copper s'); c.wait(500)
    c.tap(c.el("[...document.querySelectorAll('#pick-menu .mi')].find((e) => !e.hidden)"), 600, after=700)
    c.tap(c.el("document.querySelector('#insp .mixrow input')"), 600, after=200); c.key('Control+a'); c.type('0.5'); c.key('Enter'); c.wait(1500)


@clip('start-run', "await H.example('Blood red iron', { panel: false });\n")
def _(c):
    c.tap('#btn-run', 700, after=700)
    hold(c, 'bottle:1', 19.5, -21, 1100)
    c.tap('#btn-run', 600, after=500); c.tap('#btn-reset', 600, after=1100)


# ---- Pouring, dripping, filtering -------------------------------------------------------------------
@clip('po-hand', "await H.custom('Pouring', [H.part('bench', 8, 0, { w: 44 }), H.part('beaker', 0, 0, { size: '250', ...H.has(80, 'h3po4 0.018', 'uni 20') }), H.part('bottle', 16, 0, { size: '100', ...H.has(80, 'naoh 0.1') })], { panel: false, run: true });\n" + view(-16, -26, 30, 4))
def _(c):
    hold(c, 'bottle:1', 6.4, -15, 4200)
    c.wait(1500)


@clip('po-titrate', "await H.custom('Titration', H.of('Titration of an acid with a lye').filter((p) => p.type !== 'sheet' && p.type !== 'text'), { panel: false, run: true, settings: { rate: 3 } });\nconst b = CLIP.part('burette:1'); b.props.open = false; b.props.rate = 90; b.props.stop = 0; H.A().commit(); H.A().resetSim(); H.A().setRunning(true);\n" + view(-18, -50, 28, 4))
def _(c):
    t = c.at(0, -17.1)
    c.tap(t, 700, after=5300)
    c.tap(t, 300, after=700)
    for _ in range(2):
        c.tap(t, 200, after=350); c.tap(t, 200, after=500)
    c.wait(1300)


@clip('po-filter', "await H.custom('Filter', [H.part('bench', 7, 0, { w: 46 }), H.part('stand', -9, 0, { h: 34, a: 18, arm: 9 }), H.part('funnel', 0, -13), H.part('beaker', 0, 0, H.has(0)), H.part('beaker', 18, 0, { size: '100', ...H.has(60, 'cuso4 0.2', 'naoh 0.25') }, { id: 'a' })], { panel: false, run: true, settings: { rate: 2 } });\nawait H.sleep(1500);\n" + view(-14, -36, 30, 4))
def _(c):
    hold(c, 'a', 6.2, -22, 5200)
    c.js('H.A().scene.settings.rate = 10; H.A().updateSpeedTitle()'); c.wait(3500)


# ---- Heating and distilling -------------------------------------------------------------------------
@clip('he-plate', "await H.custom('Ice', [H.part('bench', 0, 0, { w: 40 }), H.part('plate', 0, 0, { on: false, heat: 400 }, { id: 'p' }), H.part('beaker', 0, -4.5, { size: '250', T0: 0, ...H.has(40, 'ice 90') }), H.line('thermo', 2, -24, 2, -5.6)], { panel: true, settings: { rate: 60 }, run: true });\nawait H.select('plate:1');\n")
def _(c):
    c.tap(c.el(row('Heats')), 700, after=6800)


@clip('he-burner', "await H.custom('Magnesium', H.of('Burning magnesium').filter((p) => p.type !== 'text'), { panel: false, settings: { rate: 5 }, run: true });\nCLIP.part('burner:1').props.on = false; H.A().commit(); H.A().resetSim(); H.A().setRunning(true);\n")
def _(c):
    c.wait(400)
    c.tap(c.at(0, -0.8), 700, after=7600)


@clip('he-distill', "await H.example('Distilling wine', { panel: false });\nconst W = H.A(); W.scene.components = W.scene.components.filter((p) => p.type !== 'sheet'); W.scene.settings.rate = 60; const f = W.scene.components.find((p) => p.type === 'round'); f.props.T0 = 88; W.scene.components.find((p) => p.type === 'plate').props.heat = 450; W.commit(); W.resetSim(); await H.sleep(200);\n" + view(-14, -40, 38, 5))
def _(c):
    c.tap('#btn-run', 700, after=7500)


# ---- Gases ------------------------------------------------------------------------------------------
@clip('ga-syringe', "await H.custom('Hydrogen', H.of('Hydrogen from zinc and acid').filter((p) => p.type !== 'sheet' && p.type !== 'text'), { panel: false, settings: { rate: 60 } });\n")
def _(c):
    c.tap('#btn-run', 700, after=6500)


@clip('ga-splint', "await H.example('Three gases, one splint', { panel: false });\n")
def _(c):
    c.tap('#btn-run', 600, after=1700)
    p = c.at(-4, -15.2)
    c.move(p, 500); c.page.mouse.down(); c.wait(150)
    for x in (14, 28):
        q = c.at(x - 4, -15.2); c._glide((p[0] + q[0]) / 2, q[1] - 60, 450); c._glide(*q, 500); c.wait(1500)
    c.page.mouse.up(); c.wait(600)


# ---- Cells and electrolysis -------------------------------------------------------------------------
@clip('el-cell', "await H.custom('Cell', H.of('Daniell cell').filter((p) => p.type !== 'sheet' && p.type !== 'text' && p.type !== 'wire'), { panel: false, run: true });\nH.dock('wire');\n")
def _(c):
    for a, b in (((14.2, -11.8), (8.7, -22.4)), ((-1.2, -11.8), (4.3, -22.4))):
        c.js("H.dock('wire')"); c.tap(PART.format('wire'), 550, after=250); c.drag(c.at(*a), c.at(*b), 700, after=450); c.key('Escape'); c.wait(200)
    c.wait(1800)


@clip('el-lysis', "await H.custom('Electrolysis', H.of('Water taken apart').filter((p) => p.type !== 'text'), { panel: true, run: true, settings: { rate: 3 } });\nCLIP.part('supply:1').props.on = false; H.A().commit(); await H.select('supply:1');\n")
def _(c):
    c.tap(c.el(row('On')), 700, after=4200)
    c.tap(c.el(row('On')), 600, after=1400)


# ---- What goes on inside ----------------------------------------------------------------------------
@clip('se-close', "await H.custom('Close-up', [H.part('bench', 4, 0, { w: 40 }), H.part('beaker', 0, 0, { size: '250', ...H.has(100, 'nacl 0.1') }), H.part('bottle', 14, 0, { size: '100', ...H.has(80, 'agno3 0.1') }), H.line('closeup', 28, -18, 1, -2)], { panel: false, run: true });\n" + view(-14, -29, 38, 4))
def _(c):
    c.wait(900)
    hold(c, 'bottle:1', 6.4, -15, 4200)
    c.wait(1300)


@clip('se-panel', "await H.example('Copper: blue, bluer, deep blue', { panel: true, run: true });\n")
def _(c):
    c.tap(c.at(0, -5.2), 700, after=500)
    c.js("document.querySelector('#insp .species').scrollIntoView({ behavior: 'smooth', block: 'center' })"); c.wait(4500)


@clip('se-graph', "await H.example('A warm pack', { panel: true, graph: false });\nH.A().scope.traces.length = 0; await H.select('beaker:1'); CLIP.text('#insp .ro span', 'Temperature').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap(c.el("CLIP.text('#insp .ro', 'Temperature').querySelector('.ro-graph')"), 700, after=700)
    c.tap('#btn-run', 700, after=3800)


# ---- Measurements -----------------------------------------------------------------------------------
@clip('me-sheet', "await H.example('Titration by conductivity', { panel: false });\n")
def _(c):
    c.wait(500)
    p = c.page.evaluate("() => { const q = SHEET_PILL(sheetBox(CLIP.part('sheet:1'))); return CLIP.world(q[0] + q[2] / 2, q[1] + q[3] / 2); }")
    c.tap(p, 800, after=1500)
    c.js("H.$('#bn-how-box').scrollIntoView({ behavior: 'smooth', block: 'center' })"); c.wait(3000)


@clip('me-auto', "await H.example('A cold pack', { panel: false });\nH.A().bench.change((t) => { t.rows = []; delete t.res; }); H.A().scene.settings.rate = 30; H.A().commit(); H.A().openBench(); await H.sleep(500); H.$('#bn-auto-on').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap('#bn-auto-on', 700, after=600)
    c.key('Escape'); c.wait(400)
    c.tap('#btn-run', 700, after=5600)


@clip('me-sweep', "await H.example('How much copper is in it', { panel: false });\nH.A().bench.change((t) => { t.rows = []; delete t.res; }); await H.sleep(300); H.A().openBench(); await H.sleep(500); H.$('#bn-go').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap('#bn-go', 800, after=300)
    c.page.wait_for_function("() => !app.bench.busy", timeout=15000)
    c.wait(300); c.js("H.$('#bn-canvas').scrollIntoView({ behavior: 'smooth', block: 'center' })"); c.wait(2200)


# ---- Nova -------------------------------------------------------------------------------------------
@clip('nv-key', "await H.example('Daniell cell', { graph: false });\nH.A().openSettings(); await H.sleep(500); H.$('#ai-group').scrollIntoView({ block: 'center' }); await H.sleep(300);\n")
def _(c):
    c.tap('#ai-provider [data-value="anthropic"]', 700, after=700)
    c.tap('#ai-provider [data-value="openai"]', 600, after=700)
    c.tap('#ai-provider [data-value="gemini"]', 600, after=700)
    c.tap('#ai-key', 600, after=1200)


@clip('nv-open', "await H.example('Daniell cell', { panel: false, graph: false });\n")
def _(c):
    c.menu('nova')
    c.wait(1200)
    c.move(c.el("document.querySelector('.nv-chip')"), 700); c.wait(700)
    c.move(c.el("document.querySelectorAll('.nv-chip')[1]"), 500); c.wait(1200)


@clip('nv-ask', "await H.example('Daniell cell', { panel: false, graph: false });\n")
def _(c):
    c.tap(c.part('beaker:1'), 700, after=600)
    c.tap('#sel-ai', 700, after=2200)


# ---- Groups and stickers ----------------------------------------------------------------------------
SETUP = "[H.part('bench', 0, 0, { w: 50 }), H.part('tripod', -8, 0), H.part('burner', -8, 0), H.part('beaker', -8, -15, H.has(120, 'cuso4 0.3')), H.line('thermo', -6.5, -31, -6.5, -16)]"

@clip('gr-group', "await H.custom('Heating', " + SETUP + ", { panel: false });\n" + view(-24, -36, 24, 5))
def _(c):
    c.drag(c.at(-16, -34), c.at(1.5, 0.6), 900, after=500)
    c.tap('#sel-group', 600, after=700)
    p = c.at(-8, -19)
    c.drag(p, (p[0] + 270, p[1]), 1000, after=1000)


@clip('gr-sticker', "await H.custom('Heating', " + SETUP + ", { panel: false });\nawait H.keepIn(() => WB.stickers.open());\nH.A().editor.sel = new Set(H.A().scene.components.filter((c) => c.type !== 'bench').map((c) => c.id)); H.A().selectionChanged(); H.quiet();\n")
def _(c):
    c.tap('#sel-sticker', 700, after=1200)
    c.tap(c.text('#gallery button', 'Save here'), 700, after=1500)


@clip('gr-place', "await H.custom('Untitled', []);\n" + "await H.keepIn(() => WB.stickers.open());\n" + view(-24, -50, 24, 12))
def _(c):
    c.tap('#btn-sticker', 700, after=1200)
    c.tap(c.el("document.querySelector('#gallery .g-icon')"), 700, after=1200)
    c.tap(c.el("document.querySelector('#gallery .g-icon')"), 700, after=1200)
    c.tap(c.at(2, -15), 700, after=700)
    c.key('Escape')
    c.tap('#btn-run', 600, after=2200)


# ---- Saving and sharing -----------------------------------------------------------------------------
@clip('sv-menu', "await H.example('Colors of universal indicator', { graph: false });\nawait H.keepIn(() => H.$('[data-act=\"gallery\"]').click());\nH.quiet();\n")
def _(c):
    c.menu()
    c.tap('#mi-save-gallery', 600, after=1200)
    c.menu('gallery')
    c.wait(1800)


@clip('sv-export', "await H.example('Colors of universal indicator', { graph: false });\n")
def _(c):
    c.menu('export')
    c.wait(400)
    c.tap('[data-seg="format"] [data-value="svg"]', 700, after=600)
    c.tap('[data-seg="style"] [data-value="print"]', 600, after=600)
    c.tap('[data-seg="format"] [data-value="pdf"]', 600, after=1400)


@clip('sv-share', "await H.example('Colors of universal indicator', { graph: false });\n")
def _(c):
    c.menu('share')
    c.wait(1000)
    c.tap('#share-copy', 700, after=1600)


# ---- Live boards ------------------------------------------------------------------------------------
@clip('li-laser', "await H.example('Daniell cell', { panel: false, graph: false, run: true });\n")
def _(c):
    c.tap('[data-tool="laser"]', 450, after=250)
    c.js('CLIP.quiet(true)')
    x, y = c.page.evaluate("() => { const b = H.A().scene.components.map(worldBox), m = (i, f) => f(...b.map((q) => q[i])); return CLIP.world((m(0, Math.min) + m(2, Math.max)) / 2, (m(1, Math.min) + m(3, Math.max)) / 2); }")
    c.hover([(x + 60, y - 40), (x, y - 90), (x - 80, y), (x, y + 90), (x + 90, y), (x + 20, y - 80)], 2400)
    c.wait(900)
    c.js('CLIP.quiet(false)')


@clip('li-people', "await H.example('Daniell cell', { graph: false });\nawait H.menu('share'); await H.sleep(1200); H.A().closeSheets(); await H.sleep(400); H.quiet();\n")
def _(c):
    c.tap('#live-pill', 700, after=1600)
    c.key('Escape'); c.wait(300)
    c.menu('share')
    c.wait(1500)


# ---- Look and language ------------------------------------------------------------------------------
SETTINGS = "await H.example('Colors of universal indicator', { graph: false });\nH.A().openSettings(); await H.sleep(500);\n"


@clip('lk-theme', SETTINGS)
def _(c):
    t = c.page.evaluate("() => H.dark() ? 'light' : 'dark'")
    back = 'dark' if t == 'light' else 'light'
    c.tap(f'[data-seg="theme"] [data-value="{t}"]', 700, after=1200)
    c.tap(f'[data-seg="theme"] [data-value="{back}"]', 600, after=900)
    c.tap('[data-seg="grid"] [data-value="lines"]', 600, after=1200)


@clip('lk-lang', SETTINGS)
def _(c):
    c.tap('#lang-btn', 700, after=700)
    c.tap('#lang-menu [data-lang="hu"]', 700, after=1600)
    c.tap('#lang-btn', 600, after=600)
    c.tap('#lang-menu [data-lang="en"]', 600, after=1200)
