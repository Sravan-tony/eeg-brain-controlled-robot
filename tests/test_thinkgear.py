import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "raspberry-pi"))
from thinkgear import ThinkGear  # noqa: E402


class FakeSerial(io.BytesIO):
    def read(self, n=1):
        return super().read(n)


def packet(payload: bytes) -> bytes:
    return b"\xAA\xAA" + bytes([len(payload)]) + payload + bytes([(~sum(payload)) & 0xFF])


def test_parses_attention_meditation_and_signal():
    raw = packet(bytes([0x02, 0x00, 0x04, 0x4B, 0x05, 0x28]))
    tg = ThinkGear(FakeSerial(raw))
    assert tg.read_packet()
    assert (tg.poor_signal, tg.attention, tg.meditation) == (0, 75, 40)


def test_skips_multibyte_raw_and_eeg_power_rows():
    payload = bytes([0x80, 0x02, 0x12, 0x34, 0x83, 24]) + bytes(24) + bytes([0x04, 0x3C, 0x16, 0x5A])
    tg = ThinkGear(FakeSerial(packet(payload)))
    assert tg.read_packet()
    assert tg.attention == 60
    assert tg.blink == 90


def test_rejects_bad_checksum():
    raw = bytearray(packet(bytes([0x04, 0x50])))
    raw[-1] ^= 0xFF
    tg = ThinkGear(FakeSerial(bytes(raw)))
    assert not tg.read_packet()
    assert tg.attention == 0


def test_rejects_missing_sync():
    tg = ThinkGear(FakeSerial(b"\x00\xAA" + packet(bytes([0x04, 0x50]))))
    assert not tg.read_packet()
