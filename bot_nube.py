import requests
from bs4 import BeautifulSoup
import mysql.connector 
import datetime
import time


DB_CONFIG = {
    'host': 'TU_HOST_AQUI.com',      
    'port': 12345,                   
    'user': 'TU_USUARIO',            
    'password': 'TU_CONTRASEÑA',
    'database': 'defaultdb'          
}



def conectar_bd():
    """Establece conexión con la nube"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"Error de conexión: {err}")
        return None

def inicializar_bd():
    """Crea la tabla en el servidor si no existe."""
    conn = conectar_bd()
    if conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial_datos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                fecha_hora DATETIME,
                url_origen VARCHAR(255),
                autor VARCHAR(255),
                cita TEXT
            )
        ''')
        conn.commit()
        cursor.close()
        conn.close()
        print("Base de datos en la nube verificada/creada.")

def guardar_datos(datos):
    """Sube los datos a la nube."""
    conn = conectar_bd()
    if conn:
        cursor = conn.cursor()
        fecha_actual = datetime.datetime.now()
        
        sql = "INSERT INTO historial_datos (fecha_hora, url_origen, autor, cita) VALUES (%s, %s, %s, %s)"
        
        for d in datos:
            val = (fecha_actual, d['url'], d['autor'], d['cita'])
            cursor.execute(sql, val)
            
        conn.commit()
        cursor.close()
        conn.close()
        print(f"[NUBE] {len(datos)} registros subidos al servidor.")

MIS_URLS = [
    "https://quotes.toscrape.com/page/1/",
    "https://quotes.toscrape.com/page/2/"
]

def escanear_web(url):
    """Visita una URL y extrae la info."""
    print(f"--- Escaneando: {url} ---")
    try:
        response = requests.get(url)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            citas = soup.find_all('div', class_='quote')
            
            resultados = []
            for c in citas:
                autor = c.find('small', class_='author').text
                texto = c.find('span', class_='text').text
                
                resultados.append({
                    "url": url,
                    "autor": autor,
                    "cita": texto
                })
            return resultados
        else:
            print(f"Error {response.status_code} en {url}")
            return []
    except Exception as e:
        print(f"Error de conexión: {e}")
        return []

def iniciar_bot_continuo(intervalo_segundos=60):
    inicializar_bd()
    print("Bot iniciado. Presiona Ctrl+C para detener.")
    
    while True:
        todos_los_datos = []
        
        
        for link in MIS_URLS:
            data = escanear_web(link)
            todos_los_datos.extend(data)
            time.sleep(2) 
            
        
        if todos_los_datos:
            guardar_datos(todos_los_datos)
        
        
        print(f"Esperando {intervalo_segundos} segundos para la próxima actualización...")
        time.sleep(intervalo_segundos)

if __name__ == "__main__":
    # Ejecutar cada 30 segundos (puedes cambiar este tiempo)
    iniciar_bot_continuo(intervalo_segundos=30)
