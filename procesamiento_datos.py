import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- CONFIGURACIÓN VISUAL ---
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# ==========================================
# 1. CARGA DE DATOS
# ==========================================
print("Cargando datos...")

archivo = 'inflacion_bcrp_completo.xlsx'

if os.path.exists(archivo):
    df = pd.read_excel(archivo)
    print(f"Archivo '{archivo}' cargado exitosamente.")
else:
    print(f" ERROR: No encuentro el archivo '{archivo}'.")
    print("Asegúrate de que esté en la misma carpeta que este código.")
    exit()

# ==========================================
# 2. LIMPIEZA Y RENOMBRADO DE COLUMNAS
# ==========================================
# Nos quedamos con las primeras 6 columnas (según tu captura)
df = df.iloc[:, :6]

# Renombramos para trabajar fácil
df.columns = [
    'fecha', 
    'ipc_general', 
    'subyacente',       
    'alimentos_energia',
    'transables', 
    'alimentos_bebidas' 
]

# ==========================================
# 3. ARREGLAR FECHAS (Español a Inglés)
# ==========================================
print("Procesando fechas...")

diccionario_meses = {
    'Ene': 'Jan', 'Feb': 'Feb', 'Mar': 'Mar', 'Abr': 'Apr',
    'May': 'May', 'Jun': 'Jun', 'Jul': 'Jul', 'Ago': 'Aug',
    'Sep': 'Sep', 'Oct': 'Oct', 'Nov': 'Nov', 'Dic': 'Dec'
}

def traducir_fecha(texto):
    texto = str(texto).strip()
    mes = texto[:3]
    anio = texto[3:]
    if mes in diccionario_meses:
        return f"{diccionario_meses[mes]}-{anio}"
    return texto

df['fecha_str'] = df['fecha'].apply(traducir_fecha)
df['fecha'] = pd.to_datetime(df['fecha_str'], format='%b-%y', errors='coerce')

# ==========================================
# 4. LIMPIEZA PROFUNDA Y ESCALADO 
# ==========================================
print(" Limpiando 'n.d.' y corrigiendo escala...")

cols_datos = ['ipc_general', 'subyacente', 'alimentos_energia', 'transables', 'alimentos_bebidas']

# 1. Convertir a números (los "n.d." se vuelven vacíos/NaN)
for col in cols_datos:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# 2. Eliminar filas vacías (Esto borra Noviembre 2025 automáticamente)
df = df.dropna()

# 3. CORRECCIÓN DE ESCALA: Dividir entre 100
# Esto hace que 1.48 se convierta en 0.0148.
# Así Power BI mostrará "1.48%" en lugar de "148%".
df[cols_datos] = df[cols_datos] / 100

print(f"Datos limpios: {len(df)} meses listos.")

# ==========================================
# 5. GENERACIÓN DE GRÁFICOS (EVIDENCIA)
# ==========================================
print("Generando gráficos...")

# GRÁFICO 1: Evolución Temporal
plt.figure(figsize=(12, 6))
# Multiplicamos por 100 solo para el gráfico de Python para que se lea bien en el eje
plt.plot(df['fecha'], df['ipc_general']*100, label='Inflación General', color='#1F4E78', linewidth=2.5)
plt.plot(df['fecha'], df['alimentos_bebidas']*100, label='Alimentos y Bebidas', color='#E74C3C', linewidth=2, linestyle='--')
plt.axhline(0, color='black', linewidth=0.8)
plt.title('Impacto de los Alimentos en la Inflación Peruana (2020-2025)', fontsize=14, fontweight='bold')
plt.ylabel('Variación % Mensual')
plt.legend()
plt.tight_layout()
plt.show()

# GRÁFICO 2: Correlación
plt.figure(figsize=(8, 6))
cols_corr = ['ipc_general', 'alimentos_bebidas', 'subyacente', 'transables']
corr = df[cols_corr].corr()
sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", linewidths=1)
plt.title('Matriz de Correlaciones', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.show()

# ==========================================
# 6. DATOS
# ==========================================
print("\n" + "="*40)
print("DATOS CLAVE")
print("="*40)

correlacion = df['ipc_general'].corr(df['alimentos_bebidas'])
volatilidad_alim = df['alimentos_bebidas'].std()
volatilidad_gen = df['ipc_general'].std()
pico = df.loc[df['ipc_general'].idxmax()]

print(f"1. Correlación Inflación-Alimentos: {correlacion:.2f}")
print(f"2. Volatilidad: Alimentos es {volatilidad_alim/volatilidad_gen:.1f} veces más volátil que el índice general.")
print(f"3. Pico máximo: {(pico['ipc_general']*100):.2f}% en {pico['fecha'].strftime('%B %Y')}")
print("="*40)

# ==========================================
# 7. EXPORTAR PARA POWER BI
# ==========================================
print(" Guardando archivo limpio para Power BI...")
df.to_excel('datos_para_dashboard.xlsx', index=False)
print(" ¡LISTO! Usa el archivo 'datos_para_dashboard.xlsx' en Power BI.")