"""strip.py: a see-through strip along the bottom of the screen that pictures can walk across. Clicks fall through it.

GNOME on Wayland won't let a window choose where it goes, so this goes in through Xwayland. Nothing here draws in a GTK
callback, so it doesn't need python3-gi-cairo: hand it cairo surfaces and it moves them about.

    strip = Strip(height=200)
    strip.show(surface, x, y)      # a cairo ARGB32 surface; call again to move it
    strip.run(tick, fps=30)        # tick() returns False when it's finished
"""
import ctypes, glob, os
os.environ.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"); os.environ["GDK_BACKEND"] = "x11"; os.environ.setdefault("DISPLAY", ":0")
if "XAUTHORITY" not in os.environ:                     # coming in over ssh
    passes = glob.glob(os.environ["XDG_RUNTIME_DIR"] + "/.mutter-Xwaylandauth.*") + glob.glob(os.environ["XDG_RUNTIME_DIR"] + "/gdm/Xauthority") + glob.glob(os.path.expanduser("~/.Xauthority"))
    if passes: os.environ["XAUTHORITY"] = max(passes, key=os.path.getmtime)
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0"); gi.require_version("GdkX11", "3.0")
from gi.repository import Gdk, GdkPixbuf, GdkX11, GLib, Gtk

class Strip:
    def __init__(self, height=200):
        self.area, self.h = self._floor(), height; self.w = self.area.width
        self.win = Gtk.Window(type=Gtk.WindowType.POPUP); self.win.set_visual(self.win.get_screen().get_rgba_visual()); self.win.set_accept_focus(False)
        css = Gtk.CssProvider(); css.load_from_data(b"window, fixed { background: transparent; }")
        Gtk.StyleContext.add_provider_for_screen(self.win.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_USER)
        self.stage, self.pic = Gtk.Fixed(), Gtk.Image(); self.stage.put(self.pic, 0, 0); self.win.add(self.stage)
        self.stage.set_size_request(self.w, height); self.win.set_default_size(self.w, height); self.win.move(self.area.x, self.area.y + self.area.height - height); self.win.show_all(); self._let_clicks_through()
    def _floor(self): d = Gdk.Display.get_default(); return (d.get_primary_monitor() or d.get_monitor(0)).get_workarea()
    def settle(self):
        # Keep asking where the floor is. The first window after a login can start before Xwayland knows the screen's scale, and then
        # it's twice too wide and half off the bottom (30 December 2026: all anybody could see was his ears). Also for turning a tablet.
        a, b = self._floor(), self.area
        if (a.x, a.y, a.width, a.height) != (b.x, b.y, b.width, b.height): self.area, self.w = a, a.width; self.stage.set_size_request(self.w, self.h)
        at = (a.x, a.y + a.height - self.h)
        if tuple(self.win.get_size()) != (self.w, self.h): self.win.resize(self.w, self.h)
        if tuple(self.win.get_position()) != at: self.win.move(*at)
        return True
    def _let_clicks_through(self):
        # Ask GTK, not X. Told directly, X forgets: GTK puts its own shape back a moment after the window appears, and then
        # he's solid and nobody can click their dock (30 December 2026, the Monkey, who could not click the dock).
        gtk, cr = ctypes.CDLL("libgtk-3.so.0"), ctypes.CDLL("libcairo.so.2"); cr.cairo_region_create.restype = ctypes.c_void_p
        nothing = ctypes.c_void_p(cr.cairo_region_create()); gtk.gtk_widget_input_shape_combine_region.argtypes = [ctypes.c_void_p, ctypes.c_void_p]; gtk.gtk_widget_input_shape_combine_region.restype = None
        gtk.gtk_widget_input_shape_combine_region(ctypes.c_void_p(hash(self.win)), nothing); cr.cairo_region_destroy(nothing)
    def show(self, surface, x, y):
        surface.flush(); w, h, s = surface.get_width(), surface.get_height(), surface.get_stride(); b = bytearray(surface.get_data())
        for i in range(0, len(b), 4):                 # cairo keeps premultiplied BGRA, a pixbuf wants plain RGBA
            a = b[i + 3]
            if a: b[i], b[i + 1], b[i + 2] = (min(255, b[i + 2] * 255 // a), min(255, b[i + 1] * 255 // a), min(255, b[i] * 255 // a))
        self.pic.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(bytes(b)), GdkPixbuf.Colorspace.RGB, True, 8, w, h, s)); self.move(x, y)
    def paint(self, surface, x, y):                    # quicker than show(), for something redrawn every frame
        import io
        png = io.BytesIO(); surface.write_to_png(png); load = GdkPixbuf.PixbufLoader.new_with_type("png"); load.write(png.getvalue()); load.close()
        self.pic.set_from_pixbuf(load.get_pixbuf()); self.move(x, y)
    def hide(self): self.pic.clear()
    def move(self, x, y): self.stage.move(self.pic, int(x), int(y))
    def run(self, tick, fps=30):
        def go():
            if tick() is False: Gtk.main_quit(); return False
            return True
        GLib.timeout_add_seconds(1, self.settle); GLib.timeout_add(1000 // fps, go); Gtk.main(); self.win.destroy()

if __name__ == "__main__":                            # a raccoon crosses, left to right, for show
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 150, 150); c = cairo.Context(s); c.translate(150, 0); c.scale(-1, 1); c.select_font_face("Noto Color Emoji"); c.set_font_size(100); c.move_to(5, 115); c.show_text("🦝")
    strip = Strip(); at = [-150]; strip.show(s, at[0], 40); print("strip", strip.w, "x", strip.h, "at", strip.win.get_position())
    def tick():
        at[0] += 14; strip.move(at[0], 40 - abs((at[0] // 14) % 8 - 4) * 4); return at[0] < strip.w
    strip.run(tick)
