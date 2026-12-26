"""Volatile Triton IMU request only. No mappings, emulation or firmware writes."""
import struct
def imu_request(enabled):
    # SDL HIDAPI Steam Triton uses a 64-byte feature report, report ID 1.
    return struct.pack('<BBBBH58x',1,0x87,3,48,0x18 if enabled else 0)
def send_imu(device,enabled):
    data=imu_request(enabled)
    n=device.send_feature_report(data)
    if n!=len(data):raise OSError('Sensor request was not acknowledged')
