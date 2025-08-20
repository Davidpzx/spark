db = db.getSiblingDB('datacorp');

// Generar 1000 registros de ventas como los que hicimos con Faker
function generarVentas() {
    const productos = ["iPhone 15 Pro", "Samsung Galaxy Z Fold", "MacBook Pro M3", "iPad Air", "PlayStation 5"];
    const regiones = ["Norte", "Sur", "Este", "Oeste"];
    const ventas = [];
    
    for (let i = 0; i < 1000; i++) {
        ventas.push({
            fecha: new Date(2024, Math.floor(Math.random() * 12), Math.floor(Math.random() * 28) + 1),
            producto: productos[Math.floor(Math.random() * productos.length)],
            precio: Math.floor(Math.random() * 2000) + 100,
            cantidad: Math.floor(Math.random() * 5) + 1,
            region: regiones[Math.floor(Math.random() * regiones.length)],
            categoria: "TECNOLOGIA"
        });
    }
    return ventas;
}

db.ventas.insertMany(generarVentas());
print("✅ 1000 registros de ventas insertados en MongoDB");