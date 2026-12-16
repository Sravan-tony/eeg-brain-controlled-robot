// ThinkGear packet: 0xAA 0xAA len payload checksum
// payload codes: 0x02 poor signal, 0x04 attention, 0x05 meditation, 0x80 raw (2 bytes), 0x83 EEG power (24 bytes)
const uint8_t ENA = 5, IN1 = 6, IN2 = 7, IN3 = 8, IN4 = 9, ENB = 3, LED = 13;
const uint8_t ATTENTION_GO = 60;

uint8_t payload[170];
uint8_t poorSignal = 200, attention = 0, meditation = 0;

uint8_t readByte() { while (!Serial.available()) {} return Serial.read(); }

void drive(bool go) {
  digitalWrite(IN1, go); digitalWrite(IN2, LOW);
  digitalWrite(IN3, go); digitalWrite(IN4, LOW);
  analogWrite(ENA, go ? 160 : 0); analogWrite(ENB, go ? 160 : 0);
}

bool readPacket() {
  if (readByte() != 0xAA || readByte() != 0xAA) return false;
  uint8_t len = readByte();
  if (len > 169) return false;
  uint8_t sum = 0;
  for (uint8_t i = 0; i < len; i++) { payload[i] = readByte(); sum += payload[i]; }
  if ((uint8_t)(~sum) != readByte()) return false;

  for (uint8_t i = 0; i < len; i++) {
    switch (payload[i]) {
      case 0x02: poorSignal = payload[++i]; break;
      case 0x04: attention  = payload[++i]; break;
      case 0x05: meditation = payload[++i]; break;
      case 0x80: i += 3; break;            // code, len(2), 2 bytes raw
      case 0x83: i += 25; break;           // code, len(24), 24 bytes
      default: break;
    }
  }
  return true;
}

void setup() {
  Serial.begin(57600);
  { const uint8_t pins[] = {ENA, IN1, IN2, IN3, IN4, ENB, LED}; for (uint8_t p : pins) pinMode(p, OUTPUT); }
  drive(false);
}

void loop() {
  if (!readPacket()) return;
  bool goodSignal = poorSignal == 0;
  digitalWrite(LED, !goodSignal);
  drive(goodSignal && attention >= ATTENTION_GO);
}
