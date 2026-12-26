"""Valve Triton HID reader. Optional, session-only IMU request."""
import hid,struct,time,threading
from motion import send_imu
BITS='A B X Y QAM R3 MENU R4 R5 R1 DOWN RIGHT LEFT UP VIEW L3 STEAM L4 L5 L1 RS_TOUCH RP_TOUCH RP_CLICK R2_CLICK LS_TOUCH LP_TOUCH LP_CLICK L2_CLICK R_GRIP L_GRIP'.split()
def decode(p):
    if len(p)<46 or p[0] not in (66,69,71):return
    buttons,lt,rt,lx,ly,rx,ry=struct.unpack_from('<I6h',p,2)
    pads=struct.unpack_from('<hhHhhH',p,20 if p[0]==71 else 18)
    imu=struct.unpack_from('<6h',p,34)
    return buttons,(lt,rt),(lx,ly,rx,ry),pads,imu
class MotionClock:
    """Button reports can advance even when the last IMU sample is frozen."""
    def __init__(self):
        self.previous=None
        self.changed=-1.
    def update(self,report,now):
        stamp=report[32:34] if report[0]==71 else report[30:34]
        if self.previous is not None and stamp!=self.previous:self.changed=now
        self.previous=stamp
        return now-self.changed<.24

def transport(d):
    pid=d['product_id']
    if pid==0x1302:return 'usb'
    if pid==0x1303:return 'ble'
    if pid in (0x1304,0x1305) and 2<=d['interface_number']<=5:return 'puck'
def devices():
    return sorted((d for d in hid.enumerate(0x28de) if d['usage_page']>=65280 and d['usage']==1 and transport(d)),key=lambda d:(d['product_id'],d['interface_number']))
class Reader:
    def __init__(self):
        self.frame=None
        self.motion_live=False
        self.want_motion=False
        self.own_motion=False
        self.motion_error=False
        self.seen=0
        self.stop=threading.Event()
        self.until=[0.]*30
        self.worker=threading.Thread(target=self.loop,daemon=True)
        self.worker.start()
    def close(self):
        self.stop.set();self.worker.join(1)
    def loop(self):
        while not self.stop.is_set():
            try:slots=devices()
            except OSError:slots=[]
            for d in slots:
                if self.stop.is_set():return
                h=hid.device()
                self.own_motion=False
                attempted=False
                opened=time.monotonic()
                try:
                    h.open_path(d['path'])
                    clock=MotionClock()
                    last=time.monotonic()
                    while not self.stop.is_set() and time.monotonic()-last<.38:
                        raw=h.read(128,70)
                        if not raw:break
                        f=decode(bytes(raw))
                        if f is None:continue
                        last=time.monotonic()
                        self.motion_live=clock.update(raw,last)
                        # Only take ownership when Steam has not already provided a stream.
                        if not self.want_motion:
                            if self.own_motion:
                                try:send_imu(h,False)
                                except OSError:self.motion_error=True
                                self.own_motion=False
                            attempted=False
                        elif not self.motion_live and not attempted and last-opened>.40 and transport(d) in ('usb','puck'):
                            attempted=True
                            try:
                                send_imu(h,True)
                                self.own_motion=True
                            except OSError:self.motion_error=True
                        if not self.motion_live:f=(*f[:4],(0,)*6)
                        self.seen|=f[0]
                        mask=f[0]&0x3fffffff
                        while mask:
                            b=mask & -mask;mask-=b
                            self.until[b.bit_length()-1]=last+.063
                        self.frame=(last,f,transport(d))
                except (OSError,ValueError):pass
                finally:
                    if self.own_motion:
                        try:send_imu(h,False)
                        except (OSError,ValueError):pass
                        self.own_motion=False
                    self.motion_live=False
                    h.close()
            self.stop.wait(.25)
    def current(self):
        a=self.frame
        if a and time.monotonic()-a[0]<.21:return a[1],a[2]
        return None,None
