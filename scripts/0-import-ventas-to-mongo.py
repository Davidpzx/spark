#!/usr/bin/env python3
import pandas as pd
from pymongo import MongoClient
import os
from datetime import datetime
import re

# Configuración - USA EL NOMBRE EXACTO DE TU ARCHIVO
CSV_VENTAS = '/data/ventas_datacorp.csv'

# Conectar a MongoDB
try:
    client = MongoClient('mongodb://mongodb:27017/')
    db = client.datacorp
    
    # Verificar si el archivo existe
    if os.path.exists(CSV_VENTAS):
        print("📦 Importando ventas_datacorp.csv a MongoDB...")
        
        # Leer CSV con tus columnas exactas
        df_ventas = pd.read_csv(CSV_VENTAS)
        
        # Convertir fecha - FORMATO CORREGIDO
        if 'fecha' in df_ventas.columns:
            # Limpiar la cadena de fecha removiendo la parte entre paréntesis
            df_ventas['fecha_clean'] = df_ventas['fecha'].str.replace(r'\s*\(.*\)', '', regex=True)
            
            # Convertir con formato específico
            df_ventas['fecha'] = pd.to_datetime(
                df_ventas['fecha_clean'], 
                format='%a %b %d %Y %H:%M:%S GMT%z',
                errors='coerce'
            )
            
            # Eliminar columna temporal
            df_ventas = df_ventas.drop('fecha_clean', axis=1)
            
            # Verificar conversión
            print(f"✅ Fechas convertidas. No nulas: {df_ventas['fecha'].notna().sum()}/{len(df_ventas)}")
        
        # Verificar columnas
        print("📋 Columnas detectadas:", list(df_ventas.columns))
        print("📊 Total de registros:", len(df_ventas))
        
        # Mostrar ejemplo de fechas convertidas
        print("📅 Ejemplo de fechas convertidas:")
        print(df_ventas[['fecha']].head())
        
        # Insertar en MongoDB (solo registros con fecha válida)
        registros_validos = df_ventas[df_ventas['fecha'].notna()].to_dict('records')
        db.ventas_reales.insert_many(registros_validos)
        
        print(f"✅ {len(registros_validos)} registros importados a MongoDB")
        
        # Crear índice para mejor performance
        db.ventas_reales.create_index([("fecha", 1)])
        print("📈 Índice creado en campo 'fecha'")
        
    else:
        print(f"❌ Archivo {CSV_VENTAS} no encontrado")
        print("📋 Coloca tu archivo ventas_datacorp.csv en la carpeta data/")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()