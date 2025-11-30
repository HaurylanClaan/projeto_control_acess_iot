import serial
import time
import threading

class ArduinoSerial:
    def __init__(self, porta="COM4", baud=9600, tentativas=10):
        self.porta = porta
        self.baud = baud
        self.tentativas = tentativas
        self.arduino = None
        self.lock = threading.Lock()

        print(f"🔌 Inicializando comunicação serial com {self.porta}...")
        self._conectar()

    def _conectar(self):
        """Tenta conectar repetidamente ao Arduino."""
        for tentativa in range(1, self.tentativas + 1):
            try:
                print(f"🔄 Tentando conectar ({tentativa}/{self.tentativas})...")
                self.arduino = serial.Serial(self.porta, self.baud, timeout=1)
                time.sleep(2)  # Tempo para o Arduino resetar
                print("✅ Arduino conectado!")
                return
            except serial.SerialException as e:
                print(f"❌ Erro ao conectar: {e}")
                time.sleep(1)

        raise ConnectionError("⛔ Não foi possível conectar ao Arduino.")

    def enviar(self, mensagem: str):
        """Envia um comando (LIBERADO ou NEGADO)."""
        with self.lock:
            try:
                if not self.arduino or not self.arduino.is_open:
                    print("⚠ Conexão perdida. Reconectando…")
                    self._conectar()

                comando = (mensagem + "\n").encode()
                print(f"➡ Enviando para Arduino: {mensagem}")
                self.arduino.write(comando)

            except serial.SerialException:
                print("⚠ Erro ao enviar, tentando reconectar…")
                self._conectar()
                time.sleep(0.5)

                # Tenta reenviar após reconectar
                self.arduino.write((mensagem + "\n").encode())

    def close(self):
        if self.arduino and self.arduino.is_open:
            self.arduino.close()
            print("🔌 Conexão com Arduino encerrada.")


#enviar para o arduino o comando
"""const int LED_VERDE = 7;     // SAÍDA digital
const int LED_VERMELHO = A0; // SAÍDA analógica

void setup() {
  Serial.begin(9600);

  pinMode(LED_VERDE, OUTPUT);
  pinMode(LED_VERMELHO, OUTPUT);

  digitalWrite(LED_VERDE, LOW);
  digitalWrite(LED_VERMELHO, LOW);

  Serial.println("Arduino pronto!");
}

void loop() {
  if (Serial.available()) {
    String comando = Serial.readStringUntil('\n');
    comando.trim();

    if (comando == "LIBERADO") {
      digitalWrite(LED_VERDE, HIGH);
      digitalWrite(LED_VERMELHO, LOW);
    } 
    else if (comando == "NEGADO") {
      digitalWrite(LED_VERDE, LOW);
      digitalWrite(LED_VERMELHO, HIGH);
    }
  }
}
"""