"""from paws import walk_at; walk_at(c, side.x, ground(side.x+off), side.dir, t*SPEED, height=85)"""
from pathlib import Path
import cairo
frames=[cairo.ImageSurface.create_from_png(str(Path(__file__).with_name(f'step-{i}.png'))) for i in range(8)]

def walk_at(c,x,ground,direction,distance,height=150):
    """Distance travelled in screen pixels, increasing either way. None for resting."""
    scale=height/150
    i=0 if distance is None else int(distance/(7*scale))%8
    c.save(); c.translate(x,ground); c.scale(direction*scale,scale); c.set_source_surface(frames[i],-81,-142); c.paint(); c.restore()
