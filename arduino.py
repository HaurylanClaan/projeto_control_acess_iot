import serial
import time

PORTA = "COM4"   # Porta certa no Windows
BAUD = 9600

print("Tentando conectar ao Arduino na porta", PORTA)

arduino = serial.Serial(PORTA, BAUD)
time.sleep(2)

print("Conectado!")

print("Acendendo LED AZUL...")
arduino.write(b"AZUL\n")
time.sleep(2)

print("Acendendo LED VERMELHO...")
arduino.write(b"VERMELHO\n")
time.sleep(2)

print("Teste concluído.")
arduino.close()


# const int LED_AZUL = 7;
# const int LED_VERMELHO = A0;

# void setup() {
#   Serial.begin(9600);

#   pinMode(LED_AZUL, OUTPUT);
#   pinMode(LED_VERMELHO, OUTPUT);

#   digitalWrite(LED_AZUL, LOW);
#   digitalWrite(LED_VERMELHO, LOW);

#   Serial.println("Arduino pronto!");
# }

# void loop() {
#   if (Serial.available()) {
#     String comando = Serial.readStringUntil('\n');
#     comando.trim();

#     if (comando == "AZUL") {
#       digitalWrite(LED_AZUL, HIGH);
#       digitalWrite(LED_VERMELHO, LOW);
#     }
#     else if (comando == "VERMELHO") {
#       digitalWrite(LED_AZUL, LOW);
#       digitalWrite(LED_VERMELHO, HIGH);
#     }
#   }
# }