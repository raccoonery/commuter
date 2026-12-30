"""Do clicks still go through the strip a few seconds in? Asks the X server, not us. Run: python3 test_clicks.py [FOLDER WITH strip.py]"""
import ctypes, sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
from strip import Strip, GLib, Gtk
import cairo
x, e = ctypes.CDLL("libX11.so.6"), ctypes.CDLL("libXext.so.6"); x.XOpenDisplay.restype = ctypes.c_void_p; d = ctypes.c_void_p(x.XOpenDisplay(None))
e.XShapeGetRectangles.restype = ctypes.c_void_p
def solid(xid):
    n, o = ctypes.c_int(), ctypes.c_int(); e.XShapeGetRectangles(d, ctypes.c_ulong(xid), 2, ctypes.byref(n), ctypes.byref(o)); return n.value      # 2 is the input shape; 0 rectangles means nothing to click on
s = Strip(120); pic = cairo.ImageSurface(cairo.FORMAT_ARGB32, 60, 60); seen = []; at = [0]
def tick():
    at[0] += 1; s.paint(pic, at[0] * 8, 20)
    if at[0] in (1, 15, 45, 90): seen.append(solid(s.win.get_window().get_xid()))
    return at[0] < 91
s.run(tick, fps=30); print("solid patches at 0, 0.5, 1.5 and 3 seconds:", seen); sys.exit(1 if any(seen) else 0)
