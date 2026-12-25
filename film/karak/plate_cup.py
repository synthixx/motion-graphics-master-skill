"""The cup of tea in the Karak film (3.0-11.3 s): a sunlit table, two sugar cubes, four minutes of sun in four seconds."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plate import *

B = .75                                                     # one beat (80 BPM)
s = Stage(Path(__file__).parent / "plates/cup", fps=30, start=3.0, end=11.0, size=(1080, 1920), exposure=.42)
s.sky("#E4E8EE", .5)
sun = s.sun(5.4, "#FFD9A6", .9)

def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (6 * u - 15) + 10)
def seg(t, a, b): return ease((t - a) / (b - a))

# ---- set
ground(bumpy(material("plaster", "#E9E1D3", rough=.72), scale=1.6, strength=.22, dist=.12, stain="#D9CDB9", stain_scale=.07))
glaze = ceramic("#F6F1E8")
saucer = lathe([(0, .28), (3.2, .28), (3.5, .2), (3.7, .28), (5.2, .62), (6.9, 1.25), (7.15, 1.36), (7.2, 1.5), (7.02, 1.56), (6.7, 1.46), (5.1, .86), (3.9, .58), (3.5, .52), (0, .52)], glaze, name="saucer")
Z = .55
cup = lathe([(0, Z + .1), (1.9, Z + .1), (2.0, Z), (2.25, Z), (2.35, Z + .2), (3.1, Z + .75), (4.0, Z + 2.1), (4.45, Z + 3.7), (4.62, Z + 5.2), (4.66, Z + 5.42),
             (4.55, Z + 5.52), (4.42, Z + 5.42), (4.28, Z + 5.1), (4.12, Z + 3.7), (3.68, Z + 2.2), (2.85, Z + 1.05), (1.9, Z + .6), (0, Z + .5)], glaze, name="cup")
handle = tube([(4.5, 0, Z + 4.55), (5.4, 0, Z + 5.0), (6.5, 0, Z + 4.4), (6.45, 0, Z + 3.0), (5.3, 0, Z + 1.95), (4.1, 0, Z + 1.9), (3.3, 0, Z + 1.9)], [.36, .36, .33, .33, .36, .42, .45], glaze)
handle.rotation_euler[2] = math.radians(-38)

TEA_Z = Z + 4.55
tea = material("tea", "#A95B2C", rough=.16, coat=.12, sss=.45, sss_color="#FF9C55", ior=1.25)
drops = [(-.7, .5, 8 * B), (.9, -.3, 9 * B)]                # where and when each sugar cube goes in
def h(x, y, t):
    r = math.hypot(x, y); z = .10 * math.exp(-(4.2 - r) / .16)          # meniscus climbs the wall
    z += .012 * math.sin(1.7 * x + 2.1 * t) * math.cos(1.3 * y - 1.6 * t)
    for x0, y0, t0 in drops: z += rings(x, y, t, x0, y0, t0, amp=.42, speed=5.2, width=.42, decay=1.5)
    return z
s_tea = Liquid(4.235, TEA_Z, tea, h); s.every_frame(s_tea.update)

# froth against the wall: the detail that says "just poured"
foam = material("foam", "#D9A06B", rough=.25, trans=.35, ior=1.2, coat=.5); rnd = random.Random(7)
for i in range(70):
    a = rnd.gauss(2.3, .5) if i < 46 else rnd.uniform(0, 6.28); r = rnd.uniform(.035, .12)
    b = ball(r, foam, (1, 1, .55)); b.location = ((4.12 - r - abs(rnd.gauss(0, .13))) * math.cos(a), (4.12 - r - abs(rnd.gauss(0, .13))) * math.sin(a), TEA_Z + .05)

# ---- sugar: two cubes in the air, two on the saucer
sugar = bumpy(material("sugar", "#F4EADB", rough=.62, sss=.5, sss_color="#FFF1DC"), scale=9, strength=.8, dist=.06, detail=3)
G = 62.                                                     # cm/s2 on screen: real gravity is too quick to read at this scale
def fall(x0, y0, t0, spin):
    def f(t):
        a = t - t0; z = TEA_Z + (-(62 * a) - .5 * G * a * a if a < 0 else -9 * a); z = z if a > -.8 else 200                       # waits above the camera (z 63), never between it and the cup
        return dict(loc=(x0, y0, max(z, 1.6)), rot=(20 + spin[0] * a, 35 + spin[1] * a, spin[2] * a))
    return f
def crown(a, v, u, x0, y0, t0):                              # thrown up by the splash, gone once it falls back in
    def f(t):
        q = min(max(0, t - t0), 2 * v / G); return dict(loc=(x0 + math.cos(a) * u * q, y0 + math.sin(a) * u * q, TEA_Z - .35 + v * q - .5 * G * q * q))
    return f
for (x0, y0, t0), sp in zip(drops, [(210, 120, 60), (-160, 190, -90)]):
    c = box((1.25, 1.25, 1.25), sugar, bevel=.12, name="cube"); s.animate(c, fall(x0, y0, t0, sp))
    for k in range(9):                                       # a small crown of drops, ballistic
        a = 6.28 * k / 9 + rnd.uniform(-.2, .2); v, u, r = rnd.uniform(9, 15), rnd.uniform(2, 4.2), rnd.uniform(.05, .13)
        d = ball(r, tea); s.animate(d, crown(a, v, u, x0, y0, t0))
for x, y, r in [(-5.35, -1.5, 18), (-5.0, -3.1, 52)]:
    c = box((1.25, 1.25, 1.25), sugar, bevel=.12); c.location = (x, y, 1.62); c.rotation_euler = (math.radians(9), math.radians(12), math.radians(r))

# ---- cardamom and a brass spoon
pod = bumpy(material("pod", "#A9B36F", rough=.55, sss=.2), scale=3, strength=.5, dist=.08)
for x, y, a, k in [(-10.5, 3.2, 30, 1.), (-11.9, 1.6, 105, .85), (-9.6, 5.0, 75, .9), (10.4, -7.6, 15, 1.), (11.8, -6.2, 80, .8)]:
    v, f, n, m = [], [], 40, 27
    for i in range(n + 1):
        u = i / n; w = .42 * math.sin(math.pi * u) ** .75
        for j in range(m): th = 6.2832 * j / m; q = w * (1 + .10 * abs(math.cos(4.5 * th))); v.append((1.9 * (u - .5), q * math.cos(th), q * math.sin(th)))
    for i in range(n): f += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    from plate import _obj
    p = _obj("pod", v, f, pod); p.location = (x, y, .4 * k); p.rotation_euler = (0, 0, math.radians(a)); p.scale = (k,) * 3
br = brass()
stem = tube([(0, -2.2, .34), (0, -4.0, .75), (0, -7.5, .7), (0, -11.5, .42)], [.34, .2, .22, .42], br); 
bowl = ball(1, br, (1.25, 1.95, .34)); bowl.location = (0, -.9, .42)
root = bpy.data.objects.new("spoon", None); bpy.context.collection.objects.link(root)
for o in (stem, bowl): o.parent = root
root.location = (10.6, 6.2, 0); root.rotation_euler = (0, 0, math.radians(-14))

# ---- the window: muntin bars and leaves between the sun and the table, out of frame; they only ever show as shadow
dark = material("gobo", "#30302E", rough=1)
gobo = bpy.data.objects.new("gobo", None); bpy.context.collection.objects.link(gobo)
for k in range(-3, 4):
    for size, loc in (((1.5, 260, .4), (k * 17, 0, 0)), ((160, 1.5, .4), (0, k * 27, 0))):
        b = box(size, dark, bevel=0); b.location = loc; b.parent = gobo
for i in range(34):
    x, y = rnd.uniform(14, 52), rnd.uniform(-46, 40); L = rnd.uniform(5, 9)
    lf = ball(1, dark, (L, L * .3, .05)); lf.location = (x, y, rnd.uniform(-6, 6)); lf.rotation_euler = (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), rnd.uniform(0, 6.28)); lf.parent = gobo
def sun_at(t):
    u = seg(t, 4.6, 9.6)                                    # four minutes... or one whole morning
    return 32 + 22 * u, -62 + 108 * u                        # elevation, azimuth
def sun_rot(t): e, a = sun_at(t); return dict(rot=(0, 90 - e, a))
s.animate(sun, sun_rot)
def gobo_pos(t):
    e, a = sun_at(t); e, a = math.radians(e), math.radians(a); D = 110
    return dict(loc=(D * math.cos(e) * math.cos(a), D * math.cos(e) * math.sin(a), D * math.sin(e)), rot=(0, 90 - math.degrees(e), math.degrees(a) + 6))
s.animate(gobo, gobo_pos)
s.still(*[o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and o.name.split('.')[0] not in ('cube', 'ball', 'ring')], *gobo.children)
for o in gobo.children: o.visible_camera = False; o.visible_glossy = False; o.visible_diffuse = False

# ---- "ready": three rings of light run out across the table, on the beat and its eighths (real objects, so the cup hides them)
glow = bpy.data.materials.new("glow"); glow.use_nodes = True; nt = glow.node_tree; nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = srgb("#E8702A"); em.inputs[1].default_value = 1.6
nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
for i in range(3):
    r = lathe([(1.0, 0), (1.0, .004), (1.045, .004), (1.045, 0)], glow, name="ring", subdiv=0)
    def run_out(t, t0=9.0 + i * B / 2):
        a = max(0, t - t0); k = 5.6 + 62 * a - 14 * a * a if t > t0 else .5
        return dict(scale=(min(k, 72),) * 2 + (6,), loc=(0, 0, .03 if t > t0 else -2))
    s.animate(r, run_out)

# ---- one camera: straight down (the dial) -> low and close -> drifting round -> straight down again (the dot)
def cam(t):
    down, up = seg(t, 3.6, 5.75), seg(t, 8.7, 10.55); k = down - up
    drift = (t - 6.2) * 7.5
    return Orbit(target=(0, 0, mix(TEA_Z, 4.6, k)), dist=mix(58, 41, k) - 3.2 * seg(t, 5.2, 8.8) * (1 - up), elev=mix(90, 27, k), azim=mix(0, -16 + drift, k), lens=mix(62, 58, k),
                 fstop=mix(5.6, .5, k), focus=(0, -3.2 * k, TEA_Z))
def mix(a, b, u): return a + (b - a) * u
s.camera(cam)
s.track("centre", lambda t: (0, 0, TEA_Z)); s.track("edge", lambda t: (4.235, 0, TEA_Z)); s.track("rim", lambda t: (4.66, 0, Z + 5.5))
s.track("table", lambda t: (0, 0, 0)); s.track("tx", lambda t: (10, 0, 0)); s.track("ty", lambda t: (0, 10, 0))
s.track("drop1", lambda t: (*drops[0][:2], TEA_Z)); s.track("drop2", lambda t: (*drops[1][:2], TEA_Z))
s.run()
