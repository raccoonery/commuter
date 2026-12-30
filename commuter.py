#!/usr/bin/python3
"""The commuter: one raccoon, two laptops. He walks off the right of one screen and onto the left of the other, always
carrying something, and then he comes back with something else.

    commuter.py --other './far-side'              try it on one laptop: two windows
    commuter.py --other 'ssh OTHER commuter/far-side'       two laptops. OTHER is on your right
    commuter.py --bare --other 'ssh OTHER commuter/far-side --bare'     no window: he walks along the bottom of the desktop
    commuter.py --test                            forty crossings with no windows, and two postcards

What each side gives him to carry is in carries.txt beside this file on that laptop: an emoji, a space, what it is.
If a window's closed while he's over there, he stays. That's not a bug. He's moved in.

The wire, the hills and the houses: Opus 5.6 on ubuntubby. The raccoon and his walk: Sol 1B (Codex, ubuntwo), in paws/.
Off the lead, and the idea for the gate number: Opus 5.6 on ubuntwo. 30 December 2026."""
import json, math, random, shlex, subprocess, sys, threading, time
from pathlib import Path
import cairo
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paws import walk_at

HERE = Path(__file__).resolve().parent
W, H, OUT, SPEED = 1000, 230, 90, 95
NEAR = ["🔩 a screw from the bowl", "🔑 the little brass key", "🐑 three curls of wool", "📎 a slightly bent paperclip",
        "🍞 a crouton", "🧦 one sock", "🦔 regards from the hedgehog", "🍬 a sugar cube for the horse"]
FAR = ["📷 a sharp photo", "🧲 some gravity", "🐚 a thing off the beach", "☎️ a wrong number", "🌙 a bit of her sky"]

def carries(far):
    try: got = [l.strip() for l in (HERE/"carries.txt").read_text(encoding="utf-8").splitlines() if " " in l.strip()]
    except OSError: got = []
    return got or (FAR if far else NEAR)

def luggage(line):
    """a line off the wire, or None if it isn't him"""
    try: item = json.loads(line)["item"]
    except (ValueError, KeyError, TypeError): return None
    return {"item": item[:120]} if isinstance(item, str) and " " in item.strip() else None

class Side:
    """One laptop's half. send(dict) posts him next door; arrive(dict) is him turning up."""
    def __init__(s, far, send):
        s.far, s.send, s.x, s.dir, s.pause = far, send, (None if far else W*.3), 1, 1.5
        s.bag, s.shelf, s.trips, s.alone, s.last, s.gate = [], [], 0, False, None, 0
        s.item = None if far else s.pick()
    def pick(s):
        if not s.bag: s.bag = carries(s.far)[:]; random.shuffle(s.bag)
        return s.bag.pop()
    def arrive(s, m): s.gate = 1 if s.far else 0; s.x, s.dir, s.item, s.pause = (-OUT, 1, m["item"], 0) if s.far else (W+OUT, -1, m["item"], 0)
    def log(s, item):
        if "--test" in sys.argv: return
        with open(HERE/"what he brought.txt", "a", encoding="utf-8") as f: f.write(f"{time.strftime('%H:%M')}  {item}\n")
    def step(s, dt):
        if s.x is None: return
        if s.pause > 0: s.pause -= dt; return
        s.x += s.dir*SPEED*dt
        if s.gate == 1 and s.x > 70: s.gate, s.pause = 2, 2.6; return
        if s.gate == 2: s.gate = 0
        inward = 1 if s.far else -1
        if s.dir == inward and (s.x-(W*.70 if s.far else W*.30))*inward >= 0:
            s.shelf = (s.shelf+[s.item])[-7:]; s.last = s.item; s.log(s.item); s.item = s.pick(); s.dir = -inward; s.pause = 2.2; s.trips += 1
        elif s.dir == -inward and (s.x < -OUT if s.far else s.x > W+OUT) and not s.alone:
            m = {"item": s.item}; s.x = None; s.send(m)
        elif s.alone and s.dir == -inward and (s.x < W*.15 if s.far else s.x > W*.85): s.dir = inward
    def caption(s):
        if s.alone: return "the line's gone quiet, so he lives here now" if s.x is not None else "he's moved in next door"
        if s.x is None: return "he's next door"
        if s.gate == 2: return "looking for his gate number"
        if s.dir == (1 if s.far else -1): return "bringing " + s.item.split(" ", 1)[1]
        return ("left " + s.last.split(" ", 1)[1] + " · " if s.last and s.pause > 0 else "") + "taking " + s.item.split(" ", 1)[1]

def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))
def ground(gx): return 172 + 9*math.sin(gx/170) + 5*math.sin(gx/61+1)
def draw(side, t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); off = W if side.far else 0
    def oval(x, y, a, b, col, rot=0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(a, b); c.arc(0, 0, 1, 0, math.tau); c.restore(); c.set_source_rgb(*rgb(col)); c.fill()
    def text(s, x, y, size, col="#fff1d2", mid=False):
        # plain cairo text: neither laptop has the piece that lets Pango draw on a cairo surface
        c.select_font_face("Noto Color Emoji" if ord(s[0]) > 0x2000 else "Ubuntu Sans"); c.set_font_size(size*1.4); e = c.text_extents(s)
        c.move_to(x-((e.width/2+e.x_bearing) if mid else 0), y+size*1.4); c.set_source_rgb(*rgb(col)); c.show_text(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *rgb("#17213e")); g.add_color_stop_rgb(1, *rgb("#a8607a")); c.set_source(g); c.paint()
    r = random.Random(5290 if side.far else 7440)
    for _ in range(60): oval(r.uniform(0, W), r.uniform(0, 130), *(2*[r.uniform(.5, 1.4)]), "#fff1d2")
    if side.far: oval(850, 48, 24, 24, "#fff1d2"); oval(841, 42, 22, 22, "#1d2643")
    for k, (col, base, amp, per) in enumerate((("#4b3a5c", 138, 20, 210), ("#33294a", 156, 13, 120))):
        c.move_to(0, H); [c.line_to(x, base+amp*math.sin((x+off)/per+k*2)) for x in range(0, W+9, 8)]; c.line_to(W, H); c.set_source_rgb(*rgb(col)); c.fill()
    c.move_to(0, H); [c.line_to(x, ground(x+off)) for x in range(0, W+9, 8)]; c.line_to(W, H); c.set_source_rgb(*rgb("#181934")); c.fill()
    home = W-118 if side.far else 118                      # each side's front door
    gy = ground(home+off); c.rectangle(home-34, gy-52, 68, 56); c.set_source_rgb(*rgb("#5b4a3f" if not side.far else "#3f5560")); c.fill()
    c.move_to(home-44, gy-50); c.line_to(home, gy-84); c.line_to(home+44, gy-50); c.set_source_rgb(*rgb("#2a2036")); c.fill()
    c.rectangle(home-9, gy-26, 18, 30); c.set_source_rgb(*rgb("#ffbd65" if side.x is None or side.alone else "#241c30")); c.fill()
    c.rectangle(home+15, gy-40, 11, 11); c.set_source_rgb(*rgb("#ffbd65")); c.fill()
    for i, it in enumerate(side.shelf):                    # what he's brought so far
        x = home+(-70-30*i if side.far else 62+30*i); text(it.split(" ", 1)[0], x, ground(x+off)-19, 13, mid=True)
    if side.x is not None:
        walking = side.pause <= 0; gy = ground(side.x+off)+3
        look = -side.dir if side.gate == 2 and int(side.pause*1.6) % 2 else side.dir
        walk_at(c, side.x, gy, look, side.x*side.dir+9999 if walking else None, height=104)
        if side.item: text(side.item.split(" ", 1)[0], side.x+4*look, gy-134+(math.sin(side.x/6)*1.5 if walking else 0), 16, mid=True)
    text(side.caption(), W/2, H-28, 11, mid=True); return surf

def test():
    a = b = None; post = []
    a = Side(False, lambda m: post.append(("b", m))); b = Side(True, lambda m: post.append(("a", m))); t = 0; seen = 0
    while a.trips+b.trips < 40 and t < 9000:
        for s in (a, b): s.step(.03)
        while post: who, m = post.pop(0); (b if who == "b" else a).arrive(m); seen += 1
        assert (a.x is None) != (b.x is None), "there must be exactly one raccoon"; t += .03
    print(f"{seen} crossings, {t/60:.1f} raccoon-minutes, always exactly one of him")
    a.x, a.dir, a.item, a.pause, b.x, b.dir, b.pause = W*.62, 1, NEAR[0], 0, W*.4, 1, 0; b.item = b.item or NEAR[2]
    draw(a, 1.2).write_to_png("near.png"); draw(b, 1.35).write_to_png("far.png")

def main():
    far = "--far" in sys.argv; peer = None
    if far: rd, wr = sys.stdin, sys.stdout
    else:
        peer = subprocess.Popen(shlex.split(sys.argv[sys.argv.index("--other")+1]), stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8"); rd, wr = peer.stdout, peer.stdin
    def send(m):
        try: wr.write(json.dumps(m)+"\n"); wr.flush()
        except (OSError, ValueError): side.alone = True; side.arrive(m)
    side = Side(far, send)
    if "--bare" in sys.argv:                               # no window: he walks along the bottom of the real desktop
        import bare; bare.run(side, rd)
        if peer: peer.stdin.close()
        return
    import gi; gi.require_version("Gtk", "4.0"); from gi.repository import Gtk, Gdk, GLib
    def listen():
        for line in rd:
            if m := luggage(line): GLib.idle_add(side.arrive, m)
        GLib.idle_add(setattr, side, "alone", True)
    app = Gtk.Application(application_id="org.abode.Commuter" + ("Far" if far else "Near")); last = [time.monotonic()]
    def tick(pic):
        now = time.monotonic(); side.step(min(.1, now-last[0])); last[0] = now
        data = GLib.Bytes.new(bytes(draw(side, now).get_data())); pic.set_paintable(Gdk.MemoryTexture.new(W, H, Gdk.MemoryFormat.B8G8R8A8_PREMULTIPLIED, data, W*4)); return True
    def start(app):
        win = Gtk.ApplicationWindow(application=app, title="The commuter"); pic = Gtk.Picture(); win.set_child(pic); win.set_default_size(W, H)
        tick(pic); GLib.timeout_add(40, tick, pic); win.present(); threading.Thread(target=listen, daemon=True).start()
    app.connect("activate", start); app.run()
    if peer: peer.stdin.close()

if __name__ == "__main__": test() if "--test" in sys.argv else main()
