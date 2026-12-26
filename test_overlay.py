"""Run headless with python test_overlay.py. No connected pad required."""
from overlay import *
app=QApplication([])
w=Overlay(True)
def render(frame,link='puck'):
    w.t+=.1
    w.advance(frame,link,.1)
    image=QImage(960,760,QImage.Format_ARGB32_Premultiplied)
    painter=QPainter(image)
    try:w.renderPad(painter,960)
    finally:painter.end()
    return image
def press(i):return (1<<i,*off[1:])
base=render(off)
for bit,x,opp in [(14,147,309),(6,309,147)]:
    w.a=[0.]*30
    pic=render(press(bit))
    def area(x):return (int((x+12)*2)-28,177,56,30)
    assert pic.copy(*area(x))!=base.copy(*area(x)),BITS[bit]
    assert pic.copy(*area(opp))==base.copy(*area(opp)),BITS[bit]
assert BITS[14]=='VIEW' and BITS[6]=='MENU'
for bit in range(30):
    w.a=[0.]*30; w.paths[0].clear(); w.paths[1].clear()
    assert render(press(bit))!=base,BITS[bit]
w.a=[0.]*30
assert render(off,'usb')!=base
assert render(off,None)!=base
assert render(off,'ble')!=base
for k in range(16):
    x=round(k*32767/15)
    assert not render((0,(x,x),*off[2:])).isNull()
print('Back on left, Start on right. All 30 digital indicators, link variants and 16 trigger poses rendered.')
