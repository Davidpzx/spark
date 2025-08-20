#!/usr/bin/env python3
import pandas as pd
from pymongo import MongoClient
import subprocess

# Conectar a MongoDB
client = MongoClient('mongodb://mongodb:27017/')
db = client.datacorp

# Exportar datos REALES (no los de ejemplo)
ventas_reales = list(db.ventas_reales.find({}, {'_id': 0}))

if ventas_reales:
    # Convertir a DataFrame y guardar CSV
    df = pd.DataFrame(ventas_reales)
    df.to_csv('/data/ventas_datacorp_processed.csv', index=False)
    
    # Subir a HDFS
    subprocess.run(['hadoop', 'fs', '-mkdir', '-p', '/datacorp'])
    subprocess.run(['hadoop', 'fs', '-put', '/data/ventas_datacorp_processed.csv', '/datacorp/'])
    print(f"✅ {len(df)} registros exportados a HDFS")
else:
    print("ℹ️  No hay datos reales en MongoDB. Usando datos de ejemplo...")
    # Aquí puede ir el código de respaldo para datos de ejemplo