# ============================================
# EJEMPLO COMPLETO PARA PROBAR CFGRIB + ANÁLISIS
# ============================================

# Importar todas las librerías necesarias
import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import pandas as pd
from datetime import datetime, timedelta
import os

# ============================================
# 1. VERIFICAR INSTALACIÓN
# ============================================
print("=" * 50)
print("VERIFICANDO INSTALACIÓN DE LIBRERÍAS")
print("=" * 50)

try:
    import cfgrib
    print(f"✓ cfgrib versión: {cfgrib.__version__}")
except ImportError as e:
    print(f"✗ Error importando cfgrib: {e}")
    print("Ejecuta: pip install cfgrib")

try:
    print(f"✓ xarray versión: {xr.__version__}")
except:
    print("✗ xarray no disponible")

try:
    import cartopy
    print(f"✓ cartopy versión: {cartopy.__version__}")
except:
    print("✗ cartopy no disponible")

print("\n" + "=" * 50)
print("CREANDO DATOS DE PRUEBA (SIMULADOS)")
print("=" * 50)

# ============================================
# 2. CREAR DATOS SIMULADOS (si no tienes GRIB real)
# ============================================

# Crear coordenadas para Europa
lats = np.linspace(35, 70, 50)  # 35°N a 70°N
lons = np.linspace(-15, 40, 60)  # 15°W a 40°E

# Crear fechas: 6 y 7 de octubre 2022
dates = [datetime(2022, 10, 6), datetime(2022, 10, 7)]

# Crear datos de temperatura simulados
np.random.seed(42)  # Para reproducibilidad

# Temperatura base (gradiente norte-sur)
base_temp = 25 - 0.5 * (lats - 35)

# Variación diaria
temp_data = []
for i, date in enumerate(dates):
    # Añadir variabilidad espacial y temporal
    day_variation = np.random.normal(0, 3, size=(len(lats), len(lons)))
    seasonal_effect = -2 if i == 0 else 1  # Día 6 más frío, día 7 más cálido
    
    # Temperatura final
    temp = np.zeros((len(lats), len(lons)))
    for j in range(len(lats)):
        for k in range(len(lons)):
            temp[j, k] = base_temp[j] + day_variation[j, k] + seasonal_effect
    
    temp_data.append(temp)

# ============================================
# 3. CREAR Dataset xarray (simulando datos GRIB)
# ============================================

# Crear Dataset para día 6
ds_day6 = xr.Dataset(
    {
        't2m': (['latitude', 'longitude'], temp_data[0]),
    },
    coords={
        'latitude': lats,
        'longitude': lons,
        'time': np.array([dates[0]]),
    },
    attrs={
        'source': 'ERA5-Land (simulado)',
        'units': '°C',
        'long_name': '2m temperature'
    }
)

# Crear Dataset para día 7
ds_day7 = xr.Dataset(
    {
        't2m': (['latitude', 'longitude'], temp_data[1]),
    },
    coords={
        'latitude': lats,
        'longitude': lons,
        'time': np.array([dates[1]]),
    }
)

print("✓ Datasets simulados creados:")
print(f"  Día 6: {ds_day6.dims}")
print(f"  Día 7: {ds_day7.dims}")

# ============================================
# 4. SIMULAR LECTURA DE ARCHIVO GRIB (si tuvieras)
# ============================================
print("\n" + "=" * 50)
print("SIMULANDO LECTURA DE ARCHIVO GRIB")
print("=" * 50)

# En un caso real, leerías así:
# ds_real = xr.open_dataset('ruta/a/tu/archivo.grib', engine='cfgrib')

print("Para leer un archivo GRIB real usarías:")
print("""
# Lectura básica
ds = xr.open_dataset('datos.grib', engine='cfgrib')

# Si hay múltiples mensajes
ds_list = cfgrib.open_datasets('datos.grib')

# Filtrando por variable específica
ds_temp = xr.open_dataset(
    'datos.grib',
    engine='cfgrib',
    backend_kwargs={'filter_by_keys': {'shortName': '2t'}}
)
""")

# ============================================
# 5. EJECUTAR ANÁLISIS (punto a del ejercicio)
# ============================================
print("\n" + "=" * 50)
print("ANÁLISIS: TEMPERATURA MÁXIMA PROMEDIADA")
print("=" * 50)

# Promedio de los dos días
tmax_avg = (ds_day6['t2m'] + ds_day7['t2m']) / 2

# Filtrar zonas entre 3 y 23°C
mask = (tmax_avg >= 3) & (tmax_avg <= 23)
zona_filtrada = tmax_avg.where(mask)

print(f"✓ Temperatura promedio calculada")
print(f"  Rango: {float(tmax_avg.min().values):.1f}°C a {float(tmax_avg.max().values):.1f}°C")
print(f"  Área dentro de 3-23°C: {float(mask.sum().values)} puntos de grilla")

# ============================================
# 6. CREAR MAPA (punto a)
# ============================================
print("\n" + "=" * 50)
print("CREANDO MAPA DE TEMPERATURAS")
print("=" * 50)

fig, axes = plt.subplots(1, 2, figsize=(16, 6),
                         subplot_kw={'projection': ccrs.PlateCarree()})

# Mapa 1: Temperatura promedio completa
ax1 = axes[0]
ax1.add_feature(cfeature.COASTLINE)
ax1.add_feature(cfeature.BORDERS, linestyle=':')
ax1.gridlines(draw_labels=True)
im1 = tmax_avg.plot(ax=ax1, transform=ccrs.PlateCarree(),
                   cmap='coolwarm', add_colorbar=True,
                   cbar_kwargs={'label': 'Temperatura (°C)'})
ax1.set_title('Temperatura promedio 6-7 oct 2022\n(Completa)')
ax1.set_extent([-15, 40, 35, 70], crs=ccrs.PlateCarree())

# Mapa 2: Solo zona 3-23°C
ax2 = axes[1]
ax2.add_feature(cfeature.COASTLINE)
ax2.add_feature(cfeature.BORDERS, linestyle=':')
ax2.gridlines(draw_labels=True)
im2 = zona_filtrada.plot(ax=ax2, transform=ccrs.PlateCarree(),
                        cmap='coolwarm', add_colorbar=True,
                        cbar_kwargs={'label': 'Temperatura (°C)'})
ax2.set_title('Temperatura promedio 6-7 oct 2022\n(Solo 3-23°C)')
ax2.set_extent([-15, 40, 35, 70], crs=ccrs.PlateCarree())

plt.tight_layout()
plt.savefig('temperatura_promedio_europa.png', dpi=150, bbox_inches='tight')
print("✓ Mapa guardado como 'temperatura_promedio_europa.png'")

# ============================================
# 7. ANÁLISIS: VARIACIÓN DE TEMPERATURAS (punto b)
# ============================================
print("\n" + "=" * 50)
print("ANÁLISIS: VARIACIÓN ENTRE DÍAS")
print("=" * 50)

variacion = ds_day7['t2m'] - ds_day6['t2m']

print(f"✓ Variación calculada")
print(f"  Cambio mínimo: {float(variacion.min().values):.2f}°C")
print(f"  Cambio máximo: {float(variacion.max().values):.2f}°C")
print(f"  Cambio promedio: {float(variacion.mean().values):.2f}°C")

# Mapa de variación
fig2 = plt.figure(figsize=(12, 8))
ax3 = plt.axes(projection=ccrs.PlateCarree())
ax3.add_feature(cfeature.COASTLINE)
ax3.add_feature(cfeature.BORDERS, linestyle=':')
ax3.gridlines(draw_labels=True)
ax3.set_extent([-15, 40, 35, 70], crs=ccrs.PlateCarree())

im3 = variacion.plot(ax=ax3, transform=ccrs.PlateCarree(),
                    cmap='RdBu_r', center=0,
                    vmin=-5, vmax=5,
                    add_colorbar=True,
                    cbar_kwargs={'label': 'ΔT (°C)', 'extend': 'both'})
ax3.set_title('Variación de temperatura (7 oct - 6 oct 2022)')

plt.tight_layout()
plt.savefig('variacion_temperatura.png', dpi=150, bbox_inches='tight')
print("✓ Mapa de variación guardado como 'variacion_temperatura.png'")

# ============================================
# 8. SIMULACIÓN DE DATOS OBSERVADOS (punto c)
# ============================================
print("\n" + "=" * 50)
print("SIMULACIÓN: DATOS OBSERVADOS vs GFS")
print("=" * 50)

# Crear 700 estaciones simuladas
np.random.seed(123)
n_stations = 700

# Coordenadas aleatorias en Europa
station_lons = np.random.uniform(-15, 40, n_stations)
station_lats = np.random.uniform(35, 70, n_stations)

# Temperaturas observadas (con algo de ruido)
station_obs = []
station_gfs = []

for i in range(n_stations):
    # Encontrar punto de grilla más cercano
    lat_idx = np.argmin(np.abs(lats - station_lats[i]))
    lon_idx = np.argmin(np.abs(lons - station_lons[i]))
    
    # Temperatura "observada" (promedio de los dos días + ruido)
    obs_temp = tmax_avg.values[lat_idx, lon_idx] + np.random.normal(0, 0.5)
    station_obs.append(obs_temp)
    
    # Temperatura GFS (simulada con error sistemático)
    gfs_temp = tmax_avg.values[lat_idx, lon_idx] + np.random.normal(0.5, 1.0)
    station_gfs.append(gfs_temp)

# Crear DataFrame
df_stations = pd.DataFrame({
    'station_id': range(1, n_stations + 1),
    'longitude': station_lons,
    'latitude': station_lats,
    'tmax_obs': station_obs,
    'tmax_gfs': station_gfs
})

# Calcular errores
df_stations['error'] = df_stations['tmax_gfs'] - df_stations['tmax_obs']
df_stations['abs_error'] = np.abs(df_stations['error'])

# Estadísticas
mae = df_stations['abs_error'].mean()
rmse = np.sqrt((df_stations['error']**2).mean())
bias = df_stations['error'].mean()

print(f"\n✓ Datos de {n_stations} estaciones creados")
print("\nESTADÍSTICAS DE ERROR (GFS vs Observaciones):")
print(f"  • MAE (Error Absoluto Medio): {mae:.2f}°C")
print(f"  • RMSE (Raíz del Error Cuadrático Medio): {rmse:.2f}°C")
print(f"  • Bias (Sesgo): {bias:.2f}°C")
print(f"  • Correlación: {df_stations['tmax_gfs'].corr(df_stations['tmax_obs']):.3f}")

# Interpretación
print("\nINTERPRETACIÓN DE FIABILIDAD:")
if mae < 1.5:
    print("  ✓ MAE < 1.5°C: Alta fiabilidad")
elif mae < 2.5:
    print("  ~ MAE 1.5-2.5°C: Fiabilidad moderada")
else:
    print("  ✗ MAE > 2.5°C: Baja fiabilidad")

if abs(bias) < 0.5:
    print("  ✓ Bias < 0.5°C: Poco sesgo sistemático")
else:
    print(f"  ~ Bias de {bias:.1f}°C: GFS tiende a {'sobrestimar' if bias > 0 else 'subestimar'}")

# ============================================
# 9. GUARDAR RESULTADOS
# ============================================
print("\n" + "=" * 50)
print("GUARDANDO RESULTADOS")
print("=" * 50)

# Guardar datos de estaciones
df_stations.to_csv('estaciones_observadas.csv', index=False)
print("✓ Datos de estaciones guardados como 'estaciones_observadas.csv'")

# Guardar estadísticas
with open('estadisticas_fiabilidad.txt', 'w') as f:
    f.write("ANÁLISIS DE FIABILIDAD GFS\n")
    f.write("=" * 30 + "\n")
    f.write(f"Fecha análisis: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    f.write(f"Período: 6-7 octubre 2022\n")
    f.write(f"Número de estaciones: {n_stations}\n\n")
    f.write("ESTADÍSTICAS:\n")
    f.write(f"MAE: {mae:.2f}°C\n")
    f.write(f"RMSE: {rmse:.2f}°C\n")
    f.write(f"Bias: {bias:.2f}°C\n")
    f.write(f"Correlación: {df_stations['tmax_gfs'].corr(df_stations['tmax_obs']):.3f}\n")

print("✓ Estadísticas guardadas como 'estadisticas_fiabilidad.txt'")

# ============================================
# 10. MOSTRAR RESULTADOS FINALES
# ============================================
print("\n" + "=" * 50)
print("RESUMEN DEL ANÁLISIS")
print("=" * 50)
print("✓ 1. Mapas creados:")
print("   - temperatura_promedio_europa.png")
print("   - variacion_temperatura.png")
print("✓ 2. Datos procesados:")
print(f"   - {len(df_stations)} estaciones meteorológicas")
print("✓ 3. Fiabilidad GFS evaluada:")
print(f"   - Error medio: {mae:.1f}°C")
print(f"   - Sesgo: {bias:.1f}°C")

# Mostrar gráfico de dispersión observado vs GFS
fig3, axes2 = plt.subplots(1, 2, figsize=(14, 6))

# Gráfico de dispersión
axes2[0].scatter(df_stations['tmax_obs'], df_stations['tmax_gfs'], 
                alpha=0.5, s=10)
axes2[0].plot([0, 25], [0, 25], 'r--', alpha=0.5, label='Línea 1:1')
axes2[0].set_xlabel('Temperatura Observada (°C)')
axes2[0].set_ylabel('Temperatura GFS (°C)')
axes2[0].set_title(f'GFS vs Observaciones (r = {df_stations["tmax_gfs"].corr(df_stations["tmax_obs"]):.3f})')
axes2[0].legend()
axes2[0].grid(True, alpha=0.3)

# Histograma de errores
axes2[1].hist(df_stations['error'], bins=30, edgecolor='black', alpha=0.7)
axes2[1].axvline(x=0, color='red', linestyle='--', alpha=0.5)
axes2[1].set_xlabel('Error GFS - Observado (°C)')
axes2[1].set_ylabel('Frecuencia')
axes2[1].set_title(f'Distribución de Errores (Bias = {bias:.2f}°C)')
axes2[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('analisis_fiabilidad_gfs.png', dpi=150, bbox_inches='tight')
print("\n✓ Gráfico de fiabilidad guardado como 'analisis_fiabilidad_gfs.png'")

# Mostrar todos los gráficos
plt.show()

print("\n" + "=" * 50)
print("¡ANÁLISIS COMPLETADO EXITOSAMENTE!")
print("=" * 50)