#!/usr/bin/env python3
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Necesario para Docker
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

print("🚀 Iniciando análisis de tendencias...")

# Inicializar Spark
try:
    spark = SparkSession.builder \
        .appName("DataCorpTendencias") \
        .master("spark://spark-master:7077") \
        .config("spark.executor.memory", "1g") \
        .config("spark.driver.memory", "1g") \
        .getOrCreate()

    print("🔥 Spark session iniciada correctamente")

except Exception as e:
    print(f"❌ Error iniciando Spark: {e}")
    exit(1)

# ========== LEER DATOS DESDE MONGODB ==========
print("📖 Leyendo datos desde MongoDB...")

try:
    # Leer de MongoDB
    df = spark.read \
        .format("mongo") \
        .option("uri", "mongodb://mongodb:27017/datacorp.ventas_reales") \
        .load()

    print(f"✅ Datos cargados: {df.count()} registros")
    print("📊 Esquema:")
    df.printSchema()

except Exception as e:
    print(f"❌ Error leyendo MongoDB: {e}")
    print("📋 Intentando leer desde CSV como respaldo...")
    
    # Respaldar: leer desde CSV
    try:
        df = spark.read.csv("/data/ventas_datacorp.csv", header=True, inferSchema=True)
        print(f"✅ CSV cargado: {df.count()} registros")
    except:
        print("❌ No se pudo cargar ningún dato")
        spark.stop()
        exit(1)

# Mostrar muestra de datos
print("👀 Primeras 5 filas:")
df.show(5)

# ========== ANÁLISIS BÁSICO ==========
print("\n" + "="*60)
print("📈 INICIANDO ANÁLISIS DE TENDENCIAS")
print("="*60)

# 1. Análisis temporal básico
print("\n📊 1. RESUMEN ESTADÍSTICO:")
df.select([count('*').alias('total_registros'),
          sum('cantidad').alias('total_ventas'),
          avg('precio').alias('precio_promedio')]).show()

# 2. Verificar columnas disponibles
columnas = df.columns
print(f"📋 Columnas disponibles: {columnas}")

# Análisis según columnas existentes
resultados = {}

if 'fecha' in columnas:
    print("\n📅 2. TENDENCIA TEMPORAL:")
    tendencia = df.withColumn("mes", date_format(col("fecha"), "yyyy-MM")) \
                 .groupBy("mes") \
                 .agg(sum("cantidad").alias("ventas_totales"), 
                      avg("precio").alias("precio_promedio")) \
                 .orderBy("mes")
    tendencia.show()
    resultados['tendencia'] = tendencia

if 'categoria' in columnas:
    print("\n🏷️  3. VENTAS POR CATEGORÍA:")
    por_categoria = df.groupBy("categoria") \
                     .agg(sum("cantidad").alias("ventas_totales"),
                          avg("precio").alias("precio_promedio")) \
                     .orderBy(desc("ventas_totales"))
    por_categoria.show()
    resultados['categoria'] = por_categoria

if 'region' in columnas:
    print("\n🌍 4. VENTAS POR REGIÓN:")
    por_region = df.groupBy("region") \
                  .agg(sum("cantidad").alias("ventas_totales"),
                       avg("precio").alias("precio_promedio")) \
                  .orderBy(desc("ventas_totales"))
    por_region.show()
    resultados['region'] = por_region

if 'producto' in columnas:
    print("\n📦 5. TOP 10 PRODUCTOS:")
    top_productos = df.groupBy("producto") \
                     .agg(sum("cantidad").alias("unidades_vendidas"),
                          avg("precio").alias("precio_promedio")) \
                     .orderBy(desc("unidades_vendidas")) \
                     .limit(10)
    top_productos.show()
    resultados['productos'] = top_productos

# ========== GUARDAR RESULTADOS ==========
print("\n💾 Guardando resultados...")

try:
    for nombre, resultado in resultados.items():
        try:
            df_pandas = resultado.toPandas()
            df_pandas.to_csv(f'/data/{nombre}_analisis.csv', index=False)
            print(f"✅ {nombre}_analisis.csv guardado")
        except:
            print(f"⚠️  Error guardando {nombre}")

except Exception as e:
    print(f"❌ Error general al guardar: {e}")

# ========== GRÁFICO SIMPLE ==========
print("\n🎨 Generando gráfico de resumen...")

try:
    plt.figure(figsize=(12, 8))
    
    # Gráfico simple basado en lo disponible
    if 'tendencia' in resultados:
        tendencia_pd = resultados['tendencia'].toPandas()
        plt.subplot(2, 2, 1)
        plt.plot(tendencia_pd['mes'], tendencia_pd['ventas_totales'], 'o-')
        plt.title('Tendencia Mensual')
        plt.xticks(rotation=45)
    
    if 'categoria' in resultados:
        cat_pd = resultados['categoria'].toPandas()
        plt.subplot(2, 2, 2)
        plt.bar(cat_pd['categoria'], cat_pd['ventas_totales'])
        plt.title('Ventas por Categoría')
        plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig('/data/analisis_tendencias.png', dpi=150, bbox_inches='tight')
    print("✅ Gráfico guardado como /data/analisis_tendencias.png")

except Exception as e:
    print(f"⚠️  Error generando gráfico: {e}")

# ========== FINALIZAR ==========
print("\n" + "="*60)
print("✅ ANÁLISIS COMPLETADO!")
print(f"📊 {len(resultados)} análisis realizados")
print("📁 Resultados guardados en /data/")
print("="*60)

spark.stop()