#cargar los datos del CSV
import pandas as pd

# El parámetro sep indica el carácter usado como separador de columnas en el archivo CSV.
# En este caso, ";" significa que las columnas están separadas por punto y coma.
df = pd.read_csv('Sales.csv', sep=';')
#####################################################################
# Parseado
# Limpiar los valores de la columna ' precio ' (quitar espacios, '$', convertir comas en puntos y a float)
df[' precio '] = (
    df[' precio ']
    # Quita los espacios en blanco
    .str.replace(' ', '', regex=False)
    # Elimina el símbolo de dólar
    .str.replace('$', '', regex=False)
    # Elimina los puntos usados como separador de miles (ej: 1.000 -> 1000)
    .str.replace('.', '', regex=False)
    # Cambia la coma decimal por punto para compatibilizar con float (ej: 80,00 -> 80.00)
    .str.replace(',', '.', regex=False)
    .astype(float)
)

# Convertir la columna 'fecha' a datetime
df['fecha'] = pd.to_datetime(df['fecha'], dayfirst=True)
#####################################################################
# 1. Calcular las ventas totales por mes
# Crear columna 'mes' (año y mes) para agrupar de forma única cada mes
df['mes'] = df['fecha'].dt.to_period('M')

# Calcular ventas totales por fila (cantidad * precio)
df['venta_total'] = df['cantidad'].astype(int) * df[' precio ']

# Agrupar por 'mes' y sumar ventas
ventas_mensuales = df.groupby('mes')['venta_total'].sum()

print(ventas_mensuales)
#####################################################################
# 2. Determinar producto más vendido y con mayor ingresos
# Producto más vendido (por cantidad de unidades)
ventas_por_producto = df.groupby('producto')['cantidad'].sum()

# idxmax() devuelve la etiqueta del índice correspondiente al valor máximo 
# (en este caso, el producto con más unidades vendidas)
producto_mas_vendido = ventas_por_producto.idxmax()
unidades_vendidas = ventas_por_producto.max()
print(f"Producto más vendido: {producto_mas_vendido} ({unidades_vendidas} unidades)")
#####################################################################
# 3. Producto con mayor ingresos (por suma de venta_total)
ingresos_por_producto = df.groupby('producto')['venta_total'].sum()
producto_mayor_ingreso = ingresos_por_producto.idxmax()
mayor_ingreso = ingresos_por_producto.max()
print(f"Producto con mayor ingresos: {producto_mayor_ingreso} (${mayor_ingreso:.2f})")
#####################################################################
# 4. Graficar ventas por mes
import matplotlib.pyplot as plt

# Graficar ventas mensuales
plt.figure(figsize=(10, 6))
ventas_mensuales.plot(kind='bar', color='skyblue')
plt.title('Ventas Totales por Mes')
plt.xlabel('Mes')
plt.ylabel('Ventas Totales ($)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("ventas_por_mes.png")
plt.show()
#####################################################################
# 5. Graficar top 5 productos por ingresos
# Obtener los 5 productos con mayores ingresos

# top5 = ingresos_por_producto.nlargest(5, 'ingreso')
top5_productos_ingresos = ingresos_por_producto.sort_values(ascending=False).head(5)

# Graficar
plt.figure(figsize=(8,5))
top5_productos_ingresos.plot(kind='bar', color='orange')
plt.title('Top 5 Productos por Ingresos')
plt.xlabel('Producto')
plt.ylabel('Ingresos Totales ($)')
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("top5_productos.png")
plt.show()
#####################################################################
# Generar un informe en formato texto y HTML de los resultados

# Informe en texto
with open("informe_ventas.txt", "w", encoding="utf-8") as txt_file:
    txt_file.write("INFORME DE VENTAS\n")
    txt_file.write("=================\n\n")
    txt_file.write("Ventas totales por mes:\n")
    for mes, total in ventas_mensuales.items():
        txt_file.write(f"- {mes}: ${total:.2f}\n")
    txt_file.write("\n")
    txt_file.write(f"Producto más vendido: {producto_mas_vendido} ({unidades_vendidas} unidades)\n")
    txt_file.write(f"Producto con mayor ingresos: {producto_mayor_ingreso} (${mayor_ingreso:.2f})\n\n")
    txt_file.write("Top 5 productos por ingresos:\n")
    for prod, ingreso in top5_productos_ingresos.items():
        txt_file.write(f"- {prod}: ${ingreso:.2f}\n")
    txt_file.write("\n")
    txt_file.write("Ver gráficos:\n")
    txt_file.write(" - ventas_por_mes.png\n")
    txt_file.write(" - top5_productos.png\n")

# Informe en HTML
html_informe = """
<html>
<head>
    <title>Informe de Ventas</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h1 { color: #333366; }
        h2 { border-bottom: 1px solid #bbb; }
        ul { list-style-type: disc; }
        table { border-collapse: collapse; width: 60%%; margin-bottom: 25px;}
        th, td { border: 1px solid #aaa; padding: 6px 12px;}
        th { background: #f6f6f6; }
    </style>
</head>
<body>
<h1>Informe de Ventas</h1>

<h2>Ventas Totales por Mes</h2>
<table>
<tr><th>Mes</th><th>Total ($)</th></tr>
%s
</table>

<h2>Producto Más Vendido</h2>
<p><strong>%s</strong> (%d unidades)</p>

<h2>Producto con Mayor Ingresos</h2>
<p><strong>%s</strong> ($%.2f)</p>

<h2>Top 5 Productos por Ingresos</h2>
<table>
<tr><th>Producto</th><th>Ingresos ($)</th></tr>
%s
</table>

<h2>Gráficos</h2>
<ul>
    <li><img src='ventas_por_mes.png' width="500"/></li>
    <li><img src='top5_productos.png' width="400"/></li>
</ul>
</body>
</html>
"""

# Filas de ventas mensuales en HTML
filas_ventas_mes = ""
for mes, total in ventas_mensuales.items():
    filas_ventas_mes += f"<tr><td>{mes}</td><td>${total:.2f}</td></tr>\n"

# Filas top 5 productos en HTML
filas_top5 = ""
for prod, ingreso in top5_productos_ingresos.items():
    filas_top5 += f"<tr><td>{prod}</td><td>${ingreso:.2f}</td></tr>\n"

# Ensamblar el HTML final
html_completo = html_informe % (
    filas_ventas_mes,
    producto_mas_vendido, unidades_vendidas,
    producto_mayor_ingreso, mayor_ingreso,
    filas_top5
)

# Guardar en archivo HTML
with open("informe_ventas.html", "w", encoding="utf-8") as html_file:
    html_file.write(html_completo)

################################################################
 # Usar Jupyter Notebook para combinar código, texto y gráficos 
 # en un solo documento. 
 # Cursor es útil allí también, ya que en VS Code (o en JupyterLab) 
 # puede guiarte en Markdown y código.

#Otra extensión: si tuvieras datos diarios más largos, 
# podrías hacer pronósticos (forecast) con modelos sencillos (media móvil). 
# Nuevamente, la IA puede introducirte a esos conceptos si se los consultas.

