"""Minimal NeuroSky ThinkGear packet parser (Brainsense / MindWave)."""


class ThinkGear:
    def __init__(self, ser):
        self.ser = ser
        self.poor_signal = 200
        self.attention = 0
        self.meditation = 0
        self.blink = 0

    def _byte(self) -> int:
        b = self.ser.read(1)
        if not b:
            raise TimeoutError("no data from headset")
        return b[0]

    def read_packet(self) -> bool:
        if self._byte() != 0xAA or self._byte() != 0xAA:
            return False
        length = self._byte()
        if length > 169:
            return False
        payload = self.ser.read(length)
        checksum = self._byte()
        if len(payload) != length or (~sum(payload)) & 0xFF != checksum:
            return False
        i = 0
        while i < length:
            code = payload[i]
            if code >= 0x80:                       # multi-byte value
                vlen = payload[i + 1]
                i += 2 + vlen
                continue
            value = payload[i + 1]
            if code == 0x02:
                self.poor_signal = value
            elif code == 0x04:
                self.attention = value
            elif code == 0x05:
                self.meditation = value
            elif code == 0x16:
                self.blink = value
            i += 2
        return True
