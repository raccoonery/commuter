"""bare.py: the commuter with no window round him. He walks along the bottom of the real desktop, in front of whatever's
there, and clicks go straight through him. The walking is commuter.Side, the pavement is strip.py, the raccoon is paws/."""
import math, sys, threading, time
import cairo
from paws import walk_at
from strip import Strip, GLib, Gtk

BOX_W, BOX_H, FEET, TALL = 420, 190, 184, 110

def sprite(side):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, BOX_W, BOX_H); c = cairo.Context(s); mid = BOX_W / 2; walking = side.pause <= 0
    look = -side.dir if side.gate == 2 and int(side.pause * 1.6) % 2 else side.dir
    walk_at(c, mid, FEET, look, side.x * side.dir + 9999 if walking else None, height=TALL)
    if side.item:
        c.select_font_face("Noto Color Emoji"); c.set_font_size(24); c.move_to(mid + 4 * look - 15, FEET - TALL - 8 + (math.sin(side.x / 6) * 1.5 if walking else 0)); c.set_source_rgb(1, 1, 1); c.show_text(side.item.split(" ", 1)[0])
    if not walking or side.alone or side.dir == (1 if side.far else -1):              # he only talks when he's got news
        words = side.caption(); c.select_font_face("Ubuntu Sans"); c.set_font_size(14)
        while c.text_extents(words).width > BOX_W - 30: words = words[:-2].rstrip("… ") + "…"
        w = c.text_extents(words).width; x, y, r = mid - w / 2 - 11, 8, 13
        c.new_path(); c.arc(x + r, y + r, r, math.pi / 2, 3 * math.pi / 2); c.arc(x + w + 22 - r, y + r, r, -math.pi / 2, math.pi / 2); c.close_path()
        c.set_source_rgba(.09, .1, .2, .88); c.fill(); c.move_to(mid - w / 2, y + 18); c.set_source_rgb(1, .95, .82); c.show_text(words)
    return s

def run(side, rd):
    home = sys.modules[type(side).__module__]; luggage = home.luggage; strip = Strip(BOX_H); home.W = strip.w; stays = [None]
    side.x = None if side.far else strip.w * .3; last = [time.monotonic()]; there = [True]
    def listen():
        for line in rd:
            if m := luggage(line): GLib.idle_add(side.arrive, m)
        GLib.idle_add(setattr, side, "alone", True)
    threading.Thread(target=listen, daemon=True).start()
    def tick():
        home.W = strip.w                                       # the screen can change size under him
        now = time.monotonic(); side.step(min(.1, now - last[0])); last[0] = now
        if side.x is None:
            if there[0]: strip.hide(); there[0] = False
        else: strip.paint(sprite(side), side.x - BOX_W / 2, 0); there[0] = True
        if side.alone: stays[0] = stays[0] or now + 600                                # no window to close, so if he moves in it's for ten minutes
        return not (side.alone and (side.x is None or now > stays[0]))
    strip.run(tick, fps=25)
