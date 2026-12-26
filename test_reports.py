from pathlib import Path
import struct
from triton import decode,BITS
assert len(BITS)==len(set(BITS))==30
for typ in (66,69,71):
 for i in range(30):
    p=bytearray(54)
    p[0]=typ
    struct.pack_into('<I6h',p,2,1<<i,32767,111,1,-2,3,-4)
    struct.pack_into('<hhHhhH',p,20 if typ==71 else 18,-32768,1000,4000,5,6,7000)
    struct.pack_into('<6h',p,34,1,2,3,-4,5,6)
    assert decode(p)==(1<<i,(32767,111),(1,-2,3,-4),(-32768,1000,4000,5,6,7000),(1,2,3,-4,5,6))
assert decode(bytes(54)) is None
assert decode(b'B') is None
print('90 HID fixtures and 2 malformed frames passed')

from triton import transport,MotionClock
for pid,name in [(0x1302,"usb"),(0x1303,"ble"),(0x1304,"puck"),(0x1305,"puck"),(0x1234,None)]:
 assert transport(dict(product_id=pid,interface_number=2))==name
assert transport(dict(product_id=0x1304,interface_number=6)) is None
for report in [66,69,71]:
 m=MotionClock()
 frame=bytearray(54);frame[0]=report
 assert not m.update(bytes(frame),1)
 frame[1]=1
 assert not m.update(bytes(frame),1.1)
 frame[32]=1
 assert m.update(bytes(frame),1.2)
 assert not m.update(bytes(frame),1.5)
print('Transport and IMU clock tests passed')

from motion import imu_request
assert imu_request(True)==bytes([1,135,3,48,24])+bytes(59)
assert imu_request(False)==bytes([1,135,3,48])+bytes(60)
print('IMU report format passed')
