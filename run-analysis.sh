#!/bin/bash
echo "🚀 Iniciando Análisis DataCorp..."
echo "================================="

# Paso 1: Iniciar contenedores
echo "📦 Iniciando Docker containers..."
docker-compose up -d

# Paso 2: Esperar que servicios estén listos
echo "⏳ Esperando que servicios inicien (30 segundos)..."
sleep 30

# Paso 3: Instalar dependencias
echo "📦 Instalando dependencias Python..."
docker exec spark-master pip install pandas pymongo matplotlib
docker exec spark-worker pip install pandas pymongo matplotlib

# Paso 4: Importar datos a MongoDB
echo "📊 Importando datos a MongoDB..."
docker exec spark-master python /scripts/0-import-ventas-to-mongo.py

# Paso 5: Ejecutar análisis Spark
echo "🔥 Ejecutando análisis con Spark..."
docker exec spark-master python /scripts/2-analisis-tendencias.py

# Paso 6: Mostrar resultados
echo ""
echo "✅ ANÁLISIS COMPLETADO!"
echo "================================="
echo "📁 Resultados guardados en: ./data/"
echo "🌐 Spark UI: http://localhost:8080"
echo "📊 MongoDB: localhost:27017"
echo ""
echo "📋 Archivos generados:"
ls -la ./data/