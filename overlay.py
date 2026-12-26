"""BurntfaceTV Controller Overlay V.1 • Qt 6 transparent desktop and OBS overlay."""
import sys,math,time,os
from collections import deque
from pathlib import Path
from PySide6.QtCore import Qt,QTimer,QRectF,QPointF,QSize,QSettings
from PySide6.QtGui import (QPainter,QPixmap,QImage,QColor,QBrush,QPen,QFont,QIcon,
                            QRadialGradient,QLinearGradient,QPainterPath,QPolygonF)
from PySide6.QtWidgets import QApplication,QWidget,QMenu,QMessageBox
from triton import Reader,BITS
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parent
CUSTOM=True
NAME='BurntfaceTV Controller Overlay V.1'
R=QRectF;P=QPointF
off=(0,(0,0),(0,0,0,0),(0,)*6,(0,)*6)
def clamp(v,a=0,b=1):return max(a,min(b,v))
def rgb(col,alpha=1):
    c=QColor(col);c.setAlphaF(clamp(alpha));return c
def pen(color,w=1):
    if color is None:return Qt.NoPen
    p=QPen(QColor(color),w);p.setCapStyle(Qt.RoundCap);p.setJoinStyle(Qt.RoundJoin);return p
def brush(col):
    if col is None:return Qt.NoBrush
    if isinstance(col,str):return QBrush(QColor(col))
    return QBrush(col)
def mock(t):
    # Explicitly selected offline motion preview. No mode or output commands.
    phase=t%9
    flags=0
    def flag(n):
        nonlocal flags
        flags|=1<<n
    for i in range(4):
        if int(t*3)%4==i:flag(i)
    for i in (20,24,29,28):flag(i)
    if phase<4:flag(25);flag(21)
    if 2<phase<3:flag(22)
    if phase>4:flag([10,11,13,12][int(t*2)%4])
    flag([17,18,7,8][int(t*1.3)%4])
    if phase>6:flag(19);flag(9)
    l,r=(.5+.5*sin(t*2.2),.5+.5*cos(t*2.2))
    if l>.96:flag(27)
    if r>.96:flag(23)
    return (flags,(l*32767,r*32767),(sin(t*3)*28500,cos(t*3)*23500,cos(t*2)*25200,sin(t*2)*21800),
          (cos(t*4)*22500,sin(t*4)*20500,2200,sin(t*3)*21000,cos(t*3)*24000,3900),
          (sin(t)*7500,6500,13800,1500*cos(t),1800*sin(t),1600*cos(2*t)))
class Overlay(QWidget):
    def __init__(self,offline=False):
        super().__init__()
        self.setWindowTitle(NAME)
        self.setWindowIcon(QIcon(str(ROOT/'Controller.ico')))
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint|Qt.Tool)
        self.config=QSettings('BurntfaceTV','Controller Overlay')
        self.demo=False;self.motion=True;self.sensor=False;self.studio=False;self.back=None;self.start=time.monotonic()
        self.a=[0.]*30;self.j=[0.]*4;self.tr=[0.,0.]
        self.paths=[deque(maxlen=13),deque(maxlen=13)]
        self.imu=[0.]*6;self.raw=off;self.link=None;self.t=0
        self.reader=None if offline else Reader()
        self.puck=QPixmap(str(ROOT/"art"/"puck.png"))
        self.body=QPixmap(str(ROOT/'art'/'chassis.png'))
        self.caps=QPixmap(str(ROOT/'art'/'switches.png'))
        self.triggers=QPixmap(str(ROOT/'art'/'hinge.png'))
        self.tilt=QPixmap(str(ROOT/'art'/'tilt.png'))
        self.car=QPixmap(str(ROOT/'art'/'formula.png'))
        if any(a.isNull() for a in (self.puck,self.body,self.caps,self.triggers,self.tilt,self.car)):raise FileNotFoundError('Missing art assets')
        self.last=time.monotonic();self.drag=None
        self.color='#ff204b' if CUSTOM else '#48abff'
        self.touch='#67ecff' if CUSTOM else '#76ffdb'
        self.scaleTo(720 if offline else int(self.config.value('width',720)))
        self.move(45,75)
        if not offline:
            self.timer=QTimer(self);self.timer.setTimerType(Qt.PreciseTimer)
            self.timer.timeout.connect(self.tick);self.timer.start(16)
    def scaleTo(self,w):
        self.setFixedSize(w,round(w*380/480))
        if self.reader:self.config.setValue('width',w)
    def tick(self):
        now=time.monotonic();dt=clamp(now-self.last,.003,.12);self.last=now
        self.t=now-self.start
        if self.demo:f,link=mock(self.t),'puck'
        else:f,link=self.reader.current()
        if not f and not self.link and max(self.a+self.tr+list(map(abs,self.j)))<.005 and not any(self.paths) and max(map(abs,self.imu))<5:return
        # Keep the puck heartbeat smooth at rest and use full rate for motion.
        if f and self.raw==f and not self.demo and not any(self.paths) and dt<.03 and getattr(self,'still',False):
            self.still=False
            return
        self.still=True
        self.advance(f or off,link,dt)
        self.update()
    def advance(self,f,link,dt):
        self.raw=f;self.link=link;b,tr,j,p,imu=f
        now=time.monotonic()
        for i in range(30):
            held=self.reader and not self.demo and link and (i<20 or i in (22,23,26,27)) and self.reader.until[i]>now
            target=1. if b&(1<<i) or held else 0.
            self.a[i]+=(target-self.a[i])*(1-math.exp(-dt*(78 if target else 21)))
        for i in range(2):
            self.tr[i]+=(clamp(tr[i]/32767)-self.tr[i])*(1-math.exp(-dt*70))
            trail=self.paths[i]
            if b&(1<<(21 if i else 25)):trail.append((self.t,p[i*3]/32768*40,-p[i*3+1]/32768*40))
            while trail and self.t-trail[0][0]>.215:trail.popleft()
        for i in range(4):
            self.j[i]+=(j[i]/32768-self.j[i])*(1-math.exp(-dt*75))
        for i in range(6):
            self.imu[i]+=(imu[i]-self.imu[i])*(1-math.exp(-dt*14))
    def paintEvent(self,event):
        p=QPainter(self)
        try:self.renderPad(p,self.width())
        finally:p.end()
    def renderPad(self,p,width):
        self.p=p
        p.setRenderHints(QPainter.Antialiasing|QPainter.TextAntialiasing|QPainter.SmoothPixmapTransform)
        p.setCompositionMode(QPainter.CompositionMode_Source)
        p.fillRect(R(0,0,width,width*380/480),QColor(self.back) if self.back else QColor(0,0,0,0))
        p.setCompositionMode(QPainter.CompositionMode_SourceOver)
        p.scale(width/480,width/480);p.translate(12,52)
        p.drawPixmap(R(-12,-60,480,400),self.body,R(self.body.rect()))
        self.connection()
        for i in (0,1):self.half(i)
        self.buttons()
        if self.motion:self.formula()
        if self.sensor:self.instrument()
        if self.demo:self.txt(156,-18,'DEMO',8,'#ffc750')
        self.p=None
    def circ(self,x,y,r,fill,stroke=None,w=1):
        self.p.setPen(pen(stroke,w));self.p.setBrush(brush(fill));self.p.drawEllipse(P(x,y),r,r)
    def box(self,x,y,w,h,r,fill,stroke=None,sw=1):
        self.p.setPen(pen(stroke,sw));self.p.setBrush(brush(fill));self.p.drawRoundedRect(R(x-w/2,y-h/2,w,h),r,r)
    def line(self,pts,col,w):
        self.p.setBrush(Qt.NoBrush);self.p.setPen(pen(col,w));self.p.drawPolyline(QPolygonF([P(*a) for a in pts]))
    def polygon(self,pts,col):
        self.p.setPen(Qt.NoPen);self.p.setBrush(brush(col));self.p.drawPolygon(QPolygonF([P(*a) for a in pts]))
    def txt(self,x,y,text,n,col,italic=False):
        font=QFont('Arial');font.setPixelSize(n);font.setBold(True);font.setItalic(italic)
        self.p.setPen(pen(col));self.p.setFont(font)
        self.p.drawText(R(x-58,y-n,116,2*n),Qt.AlignCenter,text)
    def etched(self,x,y,txt,n,v):
        self.txt(x,y+.52,txt,n,rgb('#ffffff',.34))
        self.txt(x,y-.25,txt,n,rgb('#030507',.94))
        self.txt(x,y-.25,txt,n,rgb('#ffffff',.7+.3*v))
    def glow(self,x,y,r,col,strength):
        if strength<.005:return
        grad=QRadialGradient(P(x,y),r)
        for d,a in [(0,.93),(.46,.53),(.8,.13),(1,0)]:grad.setColorAt(d,rgb(col,a*strength))
        self.circ(x,y,r,grad)
    def sprite(self,x,y,w,h,x2=None,y2=None,sx=1,sy=1,sheet=None):
        if x2 is None:x2=x
        if y2 is None:y2=y
        self.p.drawPixmap(R(x2-w*sx/2,y2-h*sy/2,w*sx,h*sy),self.caps if sheet is None else sheet,R(3*(x+12-w/2),3*(y+60-h/2),3*w,3*h))
    def connection(self):
        p=self.p;t=self.t
        if not self.link:
            self.circ(228,40,2,'#15181c','#44474c',.5);return
        led=self.touch
        strength=.84+.16*cos(t*3)
        self.glow(228,40,10,led,strength);self.circ(228,40,1.65,'#efffff')
        p.save();p.translate(228,-18)
        if self.link=='puck':
            self.box(0,-20,3,15,1,'#272b31');self.box(0,-14,9,10,2,'#24282d','#77808a',.55)
            p.drawPixmap(R(-24,-14.15,48,28.3),self.puck,R(self.puck.rect()))
            for k in range(3):
                radius=14+4*k;v=.18+.82*(.5+.5*math.cos(t*4-k*1.6))**2
                self.line([(radius*sin(i/20),radius*cos(i/20)) for i in range(-12,13)],rgb(led,v),1.55)
        elif self.link=='usb':
            self.box(0,-4,6,58,2,'#171b21','#66737e',.8);self.box(0,22,20,20,3,'#242932','#a4adb6',.7)
            self.box(0,12,14,3,1,led);self.glow(0,12,8,led,strength)
            self.line([(0,27),(0,17)],'#efefef',1);self.line([(-4,20),(-4,22),(0,24),(4,22),(4,20)],'#efefef',1)
        else:
            self.line([(-6,-5),(6,6),(0,11),(0,-11),(6,-6),(-6,5)],led,1.7)
        p.restore()
    def half(self,i):
        p=self.p;sg=1-2*i;xx=lambda x:228+sg*(x-228)
        v=self.tr[i];c=self.color;touch=self.touch;a=self.a
        click=a[23 if i else 27];bump=a[9 if i else 19]
        x=xx(91)
        self.glow(x,-7,26,c,v*.50)
        frame=round(v*15)
        p.drawPixmap(R(x-44,-44+v,88,68),self.triggers,R((frame%4)*264,(frame//4+i*4)*270,264,270))
        p.save();p.translate(x,-24+9.6*v);p.rotate(-8*sg)
        self.box(0,0,36,1.2,.6,rgb('#0b0e14',.55))
        if v>.01:self.box((v-1)*18*sg,0,v*36,1.75,.85,c if click<.3 else '#ffffff')
        p.restore()
        p.save();p.translate(x+sg*10,-13.5+5*v);p.rotate(-4*sg);p.scale(1,1-v*.15)
        self.etched(0,0,('L','R')[i]+'2',8,click)
        p.restore()
        self.sprite(xx(93),22,80,42,xx(93),22+2.4*bump,1-.04*bump,1-.12*bump)
        p.save();p.translate(xx(92),12+2*bump);p.rotate(-9*sg)
        self.box(0,0,63,10,5,rgb(c,bump*.68));self.glow(0,0,20,c,bump)
        self.etched(sg*10,-1,('L','R')[i]+'1',8,bump)
        p.restore()
        # Transparent rear paddles and capacitive grip rails
        g=a[28 if i else 29]
        pts=[(xx(21+22*(1-k/30)**2),139+k*4) for k in range(31)]
        for w,alpha in [(21,.08),(15,.14),(9,.22),(4,.77),(1,.85)]:
            self.line(pts,rgb(touch,g*alpha),w)
        for k in (0,1):
            b=a[(7 if i else 17)+k]
            x,y=xx(66-5*k),175+43*k
            p.save();p.translate(x,y);p.rotate(10*sg)
            p.scale(.81,1.12);self.glow(0,0,26,c,b)
            self.box(0,0,23,31,11,rgb(c,b*.48),rgb('#f2f6fc',.10+.65*b),1)
            if b>.02:self.box(0,0,16,24,8,rgb('#ffe9ee',b*.4))
            self.txt(0,0,('L','R')[i]+str(4+k),9,rgb('#f3f6fa',.25+.72*b))
            p.restore()
        # Stick cap travel, capacitive rim and push switch
        x,y=xx(162.45),108.68
        down=a[5 if i else 15];finger=a[20 if i else 24]
        dx=self.j[2*i]*11.2;dy=-self.j[2*i+1]*11.2
        self.glow(x,y,40,c,down)
        self.circ(x+dx*.6,y+dy*.6,17,'#101217')
        magnitude=math.hypot(dx,dy)
        if magnitude<1.65:
            self.sprite(x,y,51,51,x+dx,y+dy,1-.11*down,1-.11*down)
        else:
            tile=(round(math.atan2(dy,dx)*8/pi)%16)+(16 if magnitude>7.6 else 0)
            half=28*(1-.11*down)
            p.drawPixmap(R(x+dx-half,y+dy-half,2*half,2*half),self.tilt,R(tile%8*168,tile//8*168,168,168))
        self.circ(x+dx,y+dy,23-2*down,None,rgb(touch,.9*finger),1.45)
        self.circ(x+dx,y+dy,16-2*down,rgb(c,.57*down))
        # Pad contact is shown in the tilted surface coordinate system.
        x=xx(141.7);p.save();p.translate(x,194);p.rotate(sg*10)
        pad=a[21 if i else 25];push=a[22 if i else 26]
        self.box(0,0,92,92,14,rgb(c,.31*push),rgb(c if push>.2 else touch,max(pad*.66,push)),1.8)
        path=QPainterPath();path.addRoundedRect(R(-46,-46,92,92),14,14);p.setClipPath(path)
        pts=self.paths[i]
        for n,(stamp,u,w) in enumerate(pts):
            if n:self.line([pts[n-1][1:],(u,w)],rgb(touch,.68*clamp(1-(self.t-stamp)/.20)),1.5+n*.13)
        if pts:
            _,u,w=pts[-1];pressure=self.raw[3][i*3+2];radius=5+pressure/(1800+pressure)*10
            self.glow(u,w,28,touch,pad)
            self.circ(u,w,radius,None,rgb(touch,pad),1.3)
            self.circ(u,w,3.4,rgb('#ffffff',pad))
        p.restore()
        if CUSTOM:
            # Painted racing stripes wrapping the lower handle
            p.save();p.translate(xx(58),277);p.scale(sg,1)
            for x,w,y,col in [(-20,5,19,'#d6d8dc'),(-11,11,25,'#d71235'),(4,3,22,'#f83c58')]:
                self.polygon([(x-10,y),(x-10+w,y),(x+12,-19),(x+12-w,-19)],col)
            p.restore()
    def buttons(self):
        p=self.p;a=self.a;c=self.color
        for i,(x,y) in enumerate([(367.65,102.26),(393.9,75.9),(341.4,75.9),(367.65,49.7),(228,76)]):
            v=a[i if i<4 else 16]
            self.glow(x,y,21,c,v)
            self.sprite(x,y,30,30,x,y+1.6*v,1-.12*v,1-.12*v)
            self.circ(x,y+1.6*v,12.5-v,rgb(c,.77*v),rgb(c,v),1)
            if i!=4:self.txt(x,y+1.55*v,'ABXY'[i],15 if v<.55 else 14,'#e2e4e9')
            elif CUSTOM:
                # Center button motif, from the supplied front-view reference.
                p.save();p.translate(x,y+v)
                icon='#d6dadf'
                self.line([(-11,1),(-4,4),(4,-4)],icon,2.7)
                self.circ(-4,4,3.3,'#73767d',icon,1.1)
                self.line([(-10,1),(-4,4)],icon,2.5)
                self.circ(4,-4,4.5,'#575a62',icon,1.4)
                self.circ(4,-4,2.9,None,icon,.7)
                p.restore()
            else:
                self.line([(221,80+v),(228,70+v),(235,80+v)],'#eff4fa',2)
                self.line([(226,80+v),(228,77+v),(230,80+v)],'#eff4fa',1.7)
        for i,(x,y,b) in enumerate([(147.3,43.3,14),(308.7,43.3,6),(228,195.6,4)]):
            v=a[b];w=28 if i<2 else 39
            self.sprite(x,y,w+2,18,x,y+v,1-.08*v,1-.13*v)
            self.box(x,y+v,w-1,11,5,rgb(c,v*.82))
            if i==0:
                for k in (-1,1):self.box(x+1.35*k,y+.95*k+v,7,4.8,.4,'#43464d','#d9dce2',.87)
            if i==1:
                for k in (-2,0,2):self.line([(x-4,y+k+v),(x+4,y+k+v)],'#f3f6fa',.85)
            if i==2:
                for k in (-6,0,6):self.circ(x+k,y+v,1.4,'#e7ecf6')
        dx=a[11]-a[12];dy=a[10]-a[13]
        self.sprite(88,76,66,66,88+dx*1.7,76+dy*1.7,1-abs(dx)*.05,1-abs(dy)*.05)
        for i,(x,y) in enumerate([(0,1),(1,0),(-1,0),(0,-1)]):
            v=a[i+10];self.glow(88+x*20,76+y*20,15,c,v)
            self.line([(88+18*x+4*y,76+18*y+4*x),(88+22*x,76+22*y),(88+18*x-4*y,76+18*y-4*x)],rgb('#f4f6ff',.25+.75*v),1.4)
        if CUSTOM:
            self.txt(228,154,NAME.split('TV')[0].upper(),10,'#ecedf2',True)
            self.txt(228,164,'MOTORSPORT',7,'#ff3653',True)
    def formula(self):
        p=self.p;ax,ay,az,gx,gy,gz=self.imu
        # Body bank, steering, nose height and lateral slip are animated separately.
        bank=clamp(ax/16000+gy/5400,-1,1)
        yaw=clamp(gz/2400,-1,1);pitch=clamp(gx/2300,-1,1)
        energy=clamp((abs(gx)+abs(gy)+abs(gz)-90)/4600) if self.link else 0
        p.save();p.translate(228,294)
        for sign in (-1,1):
            p.save();p.scale(sign,1)
            for k in range(6):
                self.line([(64+k*4,-1),(66+k*4,-5)],rgb('#f8faff',.26 if k>energy*6 else .95),1.6)
            for k in range(3):
                self.line([(65,-9+7*k),(94+9*sin(self.t*8+k),-9+7*k)],rgb(self.color,energy*(.8-k*.2)),1.2)
            p.restore()
        p.translate(yaw*18,4*pitch)
        p.rotate(bank*15+yaw*4)
        p.shear(yaw*.26,0)
        self.glow(0,2,21,self.color,energy*.44)
        p.drawPixmap(R(-52,-23,104,46+pitch*4),self.car,R(259,216,922,503))
        p.restore()
    def instrument(self):
        if not self.demo and not(self.link and self.reader and self.reader.motion_live):
            self.box(228,236,68,14,5,'#16181f')
            self.txt(228,236,'IMU IDLE',8,'#ffc35b')
            return
        for k in range(3):
            y=224+k*9
            self.txt(205,y,'XYZ'[k],7,'#dddde3')
            for d in (0,1):
                x=220+d*21
                self.box(x,y,19,3,1,'#06090d')
                level=clamp(self.imu[k+d*3]/(16384 if not d else 2800),-1,1)
                self.box(x+4.5*level,y,9*abs(level),3,1,self.touch if not d else self.color)
                self.box(x,y,.6,5,.2,'#a5b2c1')
    def sensors(self):
        self.sensor=not self.sensor;self.update()
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:self.drag=e.globalPosition().toPoint()-self.frameGeometry().topLeft()
    def mouseMoveEvent(self,e):
        if self.drag is not None and e.buttons()&Qt.LeftButton:self.move(e.globalPosition().toPoint()-self.drag)
    def mouseReleaseEvent(self,e):self.drag=None
    def contextMenuEvent(self,e):
        menu=QMenu(self)
        menu.setStyleSheet('QMenu{background:#151921;color:#eff3fb;border:1px solid #454c57;padding:5px} QMenu::item{padding:6px 19px} QMenu::item:selected{background:#374860}')
        labels={'puck':'Wireless puck','usb':'USB cable','ble':'Bluetooth',None:'Waiting for controller'}
        menu.addAction('Preview mode' if self.demo else labels[self.link]).setEnabled(False)
        sensor=menu.addAction('Request gyro from controller')
        sensor.setCheckable(True);sensor.setChecked(self.reader.want_motion)
        sensor.setEnabled(not self.demo and (self.link in ('usb','puck') or self.reader.want_motion))
        sensor.triggered.connect(self.requestMotion)
        if self.reader.motion_error:menu.addAction('Sensor request failed • reconnect').setEnabled(False)
        menu.addAction('Motion sensor live' if self.link and self.reader.motion_live else 'Motion sensor idle').setEnabled(False)
        menu.addSeparator()
        for w in [480,600,720,960,1200]:
            item=menu.addAction(str(w)+' px');item.setCheckable(True);item.setChecked(self.width()==w)
            item.triggered.connect(lambda checked=False,w=w:self.scaleTo(w))
        menu.addSeparator()
        menu.addAction('Hide gyro car' if self.motion else 'Show gyro car',self.toggleMotion)
        menu.addAction('Desktop overlay' if self.studio else 'OBS window + green',self.toggleStudio)
        for name,col in [('Transparent',None),('Chroma green','#00ff00'),('Graphite','#10141c')]:
            menu.addAction(name,lambda checked=False,col=col:self.setBack(col))
        menu.addSeparator()
        menu.addAction('Hide motion check' if self.sensor else 'Show motion check',self.sensors)
        menu.addAction('Input check',self.diagnostics)
        menu.addAction('Exit demo' if self.demo else 'Animation demo',self.toggleDemo)
        menu.addAction('Close',self.close)
        menu.exec(e.globalPos())
    def requestMotion(self,enabled):
        self.reader.motion_error=False
        self.reader.want_motion=bool(enabled)
    def diagnostics(self):
        mask=self.reader.seen
        missing=[name for i,name in enumerate(BITS) if not mask&(1<<i)]
        f,l=self.reader.current()
        msg='Live input • '+str(l or 'offline')+'\n'+str(30-len(missing))+'/30 digital signals seen this session.\n\nUnseen\n'+(', '.join(missing) or 'None')
        if f:msg+='\n\nTriggers   '+str(f[1])+'\nSticks   '+str(f[2])+'\nPads X / Y / force   '+str(f[3])+'\nIMU   '+str(f[4])
        QMessageBox.information(self,'Input check',msg)
    def toggleMotion(self):self.motion=not self.motion;self.update()
    def toggleDemo(self):self.demo=not self.demo;self.start=time.monotonic();self.paths=[deque(maxlen=13),deque(maxlen=13)]
    def setBack(self,c):self.back=c;self.update()
    def toggleStudio(self):
        self.studio=not self.studio;pos=self.pos()
        self.setWindowFlags(Qt.Window if self.studio else Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint|Qt.Tool)
        self.setBack('#00ff00' if self.studio else None)
        self.move(pos);self.show()
    def keyPressEvent(self,e):
        if e.key()==Qt.Key_Escape:self.close()
    def closeEvent(self,event):
        if self.reader:self.reader.close()
        super().closeEvent(event)
        QApplication.quit()
def main():
    app=QApplication(sys.argv)
    ov=Overlay()
    if '--demo' in sys.argv:ov.toggleDemo()
    ov.show()
    return app.exec()
if __name__=='__main__':sys.exit(main())
