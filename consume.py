from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import cv2
import numpy as np
import insightface
import json
import datetime
import base64
import csv
import logging
from typing import Optional, Tuple, Dict, Any

# Tenta importar a classe ArduinoSerial (pode falhar em ambientes sem pyserial/Arduino)
try:
    from arduino import ArduinoSerial
except Exception as e:
    ArduinoSerial = None
    print(f"⚠️ Não foi possível importar ArduinoSerial: {e}")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

# Configurações
LOG_FILE = "access_log.csv"
KNOWN_FACES = "known_faces.json"
SIMILARITY_THRESHOLD = float(os.environ.get("SIMILARITY_THRESHOLD", 0.35))
DEFAULT_ARDUINO_PORT = os.environ.get("ARDUINO_PORT") or ( "COM4" if os.name == "nt" else "/dev/ttyACM0" )

# Inicializa aplicação Flask
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Inicializa Arduino (opcional)
arduino = None
if ArduinoSerial is not None:
    try:
        arduino = ArduinoSerial(DEFAULT_ARDUINO_PORT)
    except Exception as e:
        logging.warning(f"Arduino não inicializado: {e}")
        arduino = None
else:
    logging.info("ArduinoSerial não disponível — continuando sem controle de hardware.")

# Cria o arquivo de log se não existir
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "nome", "resultado"])

# Carrega modelo de reconhecimento facial
try:
    model = insightface.app.FaceAnalysis(providers=["CPUExecutionProvider"])
    model.prepare(ctx_id=0, det_size=(640, 640))
    logging.info("Modelo InsightFace carregado com sucesso.")
except Exception as e:
    logging.error(f"Erro ao carregar modelo InsightFace: {e}")
    raise

# Carrega rostos conhecidos
if os.path.exists(KNOWN_FACES):
    with open(KNOWN_FACES, "r") as f:
        try:
            known_faces: Dict[str, Any] = json.load(f)
        except json.JSONDecodeError:
            logging.warning("known_faces.json inválido — iniciando vazio.")
            known_faces = {}
else:
    known_faces = {}

def reconhecer_face(img_bgr: np.ndarray) -> Optional[np.ndarray]:
    """Retorna embedding normalizado do primeiro rosto detectado ou None."""
    if img_bgr is None:
        return None
    faces = model.get(img_bgr)
    if not faces:
        return None
    return faces[0].normed_embedding

def comparar_face(embedding: np.ndarray, known_faces: Dict[str, Any]) -> Tuple[Optional[str], float]:
    """Compara embedding com rostos conhecidos e retorna (nome, similaridade)."""
    if embedding is None:
        return None, 0.0

    melhor_nome = None
    maior_similaridade = 0.0

    for nome, dados in known_faces.items():
        # Suporta formatos: {"embedding": [...] } ou {"centroid": [...]} ou lista direta
        if isinstance(dados, dict):
            known_emb_data = dados.get("embedding") or dados.get("centroid")
        else:
            known_emb_data = dados

        if known_emb_data is None:
            continue

        # Lida com possível lista aninhada
        if isinstance(known_emb_data, list) and len(known_emb_data) > 0 and isinstance(known_emb_data[0], list):
            known_emb_data = known_emb_data[0]

        try:
            known_emb = np.array(known_emb_data, dtype=np.float32)
            similaridade = float(np.dot(embedding, known_emb))
            if similaridade > maior_similaridade:
                maior_similaridade = similaridade
                melhor_nome = nome
        except (ValueError, TypeError) as e:
            logging.warning(f"Erro ao processar embedding de {nome}: {e}")
            continue

    return melhor_nome, maior_similaridade

@app.after_request
def after_request(response):
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
    response.headers.add("Access-Control-Allow-Methods", "GET,PUT,POST,DELETE,OPTIONS")
    return response

@app.route("/analise", methods=["POST", "OPTIONS"])
def analise():
    if request.method == "OPTIONS":
        return "", 200

    try:
        data = request.get_json(force=True)
    except Exception:
        return jsonify({"erro": "JSON inválido"}), 400

    imagem_b64 = data.get("imagem")
    if not imagem_b64:
        return jsonify({"erro": "Imagem não enviada"}), 400

    try:
        img_bytes = base64.b64decode(imagem_b64)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    except Exception as e:
        logging.warning(f"Erro ao decodificar imagem: {e}")
        return jsonify({"erro": "Erro ao decodificar imagem"}), 400

    if img_bgr is None:
        return jsonify({"erro": "Imagem inválida ou não foi possível decodificar"}), 400

    embedding = reconhecer_face(img_bgr)
    nome, similaridade = comparar_face(embedding, known_faces)

    if nome and similaridade > SIMILARITY_THRESHOLD:
        resultado = "Acesso liberado"
        acesso = True
        comando = "LIBERADO"
    else:
        resultado = "Acesso negado"
        nome = nome or "Desconhecido"
        acesso = False
        comando = "NEGADO"

    # Envia comando ao Arduino se disponível
    if arduino:
        try:
            arduino.enviar(comando)
        except Exception as e:
            logging.warning(f"Falha ao enviar comando para Arduino: {e}")

    # Registra no log
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.datetime.now().isoformat(), nome, resultado])

    logging.info(f"{nome} → {resultado} (sim={similaridade:.2f})")

    return jsonify({
        "acesso": acesso,
        "nome": nome,
        "similaridade": float(similaridade),
        "mensagem": resultado
    }), 200

@app.route("/cadastro", methods=["POST", "OPTIONS"])
def cadastro():
    if request.method == "OPTIONS":
        return "", 200

    try:
        data = request.get_json(force=True)
    except Exception:
        return jsonify({"erro": "JSON inválido"}), 400

    nome = data.get("nome")
    imagem_b64 = data.get("imagem")
    if not nome or not imagem_b64:
        return jsonify({"erro": "Nome e imagem são obrigatórios"}), 400

    try:
        img_bytes = base64.b64decode(imagem_b64)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    except Exception as e:
        logging.warning(f"Erro ao decodificar imagem no cadastro: {e}")
        return jsonify({"erro": "Erro ao decodificar imagem"}), 400

    if img_bgr is None:
        return jsonify({"erro": "Imagem inválida ou não foi possível decodificar"}), 400

    embedding = reconhecer_face(img_bgr)
    if embedding is None:
        return jsonify({"erro": "Nenhum rosto detectado"}), 400

    known_faces[nome] = {"embedding": embedding.tolist()}

    try:
        with open(KNOWN_FACES, "w") as f:
            json.dump(known_faces, f, indent=4)
    except Exception as e:
        logging.error(f"Erro ao salvar {KNOWN_FACES}: {e}")
        return jsonify({"erro": "Falha ao salvar cadastro"}), 500

    logging.info(f"Novo cadastro: {nome}")
    return jsonify({"mensagem": f"{nome} cadastrado com sucesso!"}), 201

@app.route("/")
def home():
    return "Servidor de reconhecimento facial ativo!", 200

if __name__ == "__main__":
    # Host/porta podem ser configurados via variáveis de ambiente
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    app.run(host=host, port=port, debug=False)
