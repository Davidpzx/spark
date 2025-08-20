#!/bin/bash
echo "📦 Instalando dependencias en los contenedores..."

# Instalar en spark-master
echo "🔧 Instalando en spark-master..."
docker exec spark-master pip install pandas pymongo matplotlib

# Instalar en spark-worker
echo "🔧 Instalando en spark-worker..."
docker exec spark-worker pip install pandas pymongo matplotlib

echo "✅ Dependencias instaladas!"