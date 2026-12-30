#!/usr/bin/python3
"""The customs officer, 1B. y=142 soles, 7 pixels per exposure at 12 fps."""
import math,cairo
from pathlib import Path
here=Path(__file__).resolve().parent
ink='191b39'; fur='929eb5'; cream='fff1d2'; back='565976'; red='dc5137'; gold='ffba4d'; sea='258984'
def fill(h): c.set_source_rgb(*(v/255 for v in bytes.fromhex(h))); c.fill()
def oval(x,y,w,h,col,angle=0):
    c.save(); c.translate(x,y); c.rotate(angle); c.scale(w,h); c.arc(0,0,1,0,math.tau); c.restore(); fill(col)
def line(w,col,*coords):
    c.move_to(*coords[:2])
    for i in range(2,len(coords),2): c.line_to(*coords[i:i+2])
    c.set_line_width(w); c.set_source_rgb(*(v/255 for v in bytes.fromhex(col))); c.stroke()
def frame(i,scale=1):
    global c
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,150*scale,150*scale); c=cairo.Context(s); c.scale(scale,scale); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    a=i*math.tau/8; bob=3*math.cos(2*a); lean=math.sin(a)
    # Tail has its own lag; lay down a dark border before the rings.
    def tail(t): return 65-50*t,106+bob*(1-t)+10*math.sin(t*4)-29*t*t+6*t*math.sin(a-.6)
    for outline in [True,False]:
        for j in range(55):
            t=j/54; r=7+5*math.sin(math.pi*t*.79)
            oval(*tail(t),r+2*outline,r+2*outline,ink if outline or int(6*t)%2==0 else fur)
    def leg(f,shade):
        j=(i+f)%8; u=max(0,(j-4)/4); lift=11*math.sin(math.pi*u)
        x=81+(14-7*j if j<=4 else -14*math.cos(math.pi*u)); y=136-lift
        line(14,shade,77,105+bob,81+(x-81)*.47+lift*.6,121+bob-lift*.55,x-3,y-1)
        oval(x+1,y-1,13,7,shade,-.14 if j>4 else 0)
    leg(4,back); leg(0,ink)
    c.translate(0,bob)
    line(15,ink,94,83,107,101,112-13*math.cos(a),102+4*lean)
    oval(80,92,29,33,ink,.23); oval(80,92,27,31,fur,.23); oval(89,95,17,24,cream,.24)
    # One postal bag, brass button.
    line(6,ink,97,72,69,105); line(3,gold,97,72,69,105)
    line(28,ink,54,106,68,106); line(24,sea,54,106,68,106)
    line(3,ink,43,104,60,110,79,104); oval(60,110,5,5,ink); oval(60,110,3,3,gold)
    line(14,ink,71,83,74-8*math.cos(a),96,79-17*math.cos(a),104-6*math.cos(a)**2)
    oval(79-17*math.cos(a),104-6*math.cos(a)**2,8,8,ink)
    # Poppy scarf, two loose ends.
    line(9,red,70,75,49,78,29,72+4*lean); line(8,red,62,76,46,85,35,84+4*lean)
    line(13,red,68,76,90,79,102,76); oval(66,76,9,9,red)
    c.translate(90,48); c.rotate(.055*lean-.075)
    for x,y in [(-28,-23),(23,-24)]:
        oval(x,y,14,17,ink); oval(x,y,11,14,fur); oval(x,y,7,9,ink)
    oval(0,-1,46,35,ink); oval(0,-1,44,33,fur)
    oval(1,7,46,28,ink); oval(1,7,44,26,cream)
    oval(31,0,13,12,ink,.37); oval(-11,0,28,13,ink,-.27)
    for x in (-4,32):
        oval(x,-2,5,6,cream); oval(x+2,-2,2.8,3.8,ink); oval(x+3,-4,1,1,cream)
    oval(22,13,21,13,cream); oval(28,9,9,6,ink); oval(26,7,2.6,1.2,cream)
    c.move_to(28,12); c.curve_to(28,21,18,22,15,17); c.set_line_width(2); c.set_source_rgb(*[v/255 for v in bytes.fromhex(ink)]); c.stroke()
    return s
if __name__=='__main__':
    strip=cairo.ImageSurface(cairo.FORMAT_ARGB32,600,300); ctx=cairo.Context(strip)
    for i in range(8):
        f=frame(i); f.write_to_png(str(here/f'step-{i}.png')); ctx.set_source_surface(f,150*(i%4),150*(i//4)); ctx.paint()
    strip.write_to_png(str(here/'lineup.png'))
