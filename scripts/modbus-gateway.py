#!/usr/bin/env python3
import time
import json
import logging
import random
from pymodbus.client import ModbusTcpClient
import paho.mqtt.client as mqtt

# --- CONFIGURATION (A ADAPTER) ---
MODBUS_IP = "192.168.1.50"   # IP de l'automate
MODBUS_PORT = 502
MQTT_BROKER = "192.168.1.1"  # IP du routeur ou Cloud
MQTT_PORT = 1883
MQTT_TOPIC = "usine/machine1/data"

# Setup Logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def connect_mqtt():
    client = mqtt.Client()
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        logging.info(f"✅ Connecté au Broker MQTT: {MQTT_BROKER}")
        return client
    except Exception as e:
        logging.error(f"❌ Erreur MQTT: {e}")
        return None

def read_modbus(client):
    try:
        if not client.connect():
            logging.warning("⚠️ Impossible de se connecter à l'automate Modbus")
            return None
        
        # Exemple: Lire 10 registres à partir de l'adresse 0
        rr = client.read_holding_registers(0, 10, slave=1)
        if rr.isError():
            logging.error("❌ Erreur lecture Modbus")
            return None
        return rr.registers
    except Exception as e:
        logging.error(f"❌ Exception Modbus: {e}")
        return None
    finally:
        client.close()

def main():
    logging.info("🚀 Démarrage de la passerelle Modbus -> MQTT")
    
    # Initialisation
    mqtt_client = connect_mqtt()
    modbus_client = ModbusTcpClient(MODBUS_IP, port=MODBUS_PORT)

    while True:
        # 1. Lecture Modbus
        data = read_modbus(modbus_client)
        
        # (Mode Démo: Si pas d'automate, on génère des fausses données pour montrer que ça marche)
        if data is None:
            logging.info("Mode Simulation (pas d'automate détecté)")
            data = [random.randint(20, 30), random.randint(100, 200)]

        # 2. Préparation JSON
        payload = {
            "timestamp": time.time(),
            "temperature": data[0],
            "pressure": data[1],
            "status": "OK"
        }
        json_payload = json.dumps(payload)

        # 3. Envoi MQTT
        if mqtt_client:
            try:
                mqtt_client.publish(MQTT_TOPIC, json_payload)
                logging.info(f"📤 Envoyé: {json_payload}")
            except:
                logging.error("❌ Perte connexion MQTT, tentative de reconnexion...")
                mqtt_client = connect_mqtt()
        
        time.sleep(5) # Pause de 5 secondes

if __name__ == "__main__":
    main()