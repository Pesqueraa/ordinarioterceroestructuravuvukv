import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

# NOTA: Este código necesita datos reales de ERA5-Land
# Aquí muestro cómo trabajar con los datos una vez descargados

# ============================================================
# PARTE A: Temperatura máxima promediada (5-6 octubre 2022)
# ============================================================

def calcular_temperatura_maxima_promedio(temperaturas_dia5, temperaturas_dia6):
    """
    Calcula la temperatura máxima promediada entre dos días
    
    Args:
        temperaturas_dia5: array 2D con temperaturas del 5 de octubre
        temperaturas_dia6: array 2D con temperaturas del 6 de octubre
    
    Returns:
        temp_max_promedio: array 2D con la temperatura máxima promediada
    """
    # Obtener la máxima de cada día
    max_dia5 = np.max(temperaturas_dia5, axis=0) if temperaturas_dia5.ndim > 2 else temperaturas_dia5
    max_dia6 = np.max(temperaturas_dia6, axis=0) if temperaturas_dia6.ndim > 2 else temperaturas_dia6
    
    # Promediar las temperaturas máximas
    temp_max_promedio = (max_dia5 + max_dia6) / 2
    
    return temp_max_promedio


# ============================================================
# PARTE B: Crear mapa del área con temperaturas 4-22°C
# ============================================================

def crear_mapa_temperaturas(latitudes, longitudes, temperaturas, temp_min=4, temp_max=22):
    """
    Crea un mapa mostrando las áreas con temperaturas entre temp_min y temp_max
    
    Args:
        latitudes: array 1D con las latitudes
        longitudes: array 1D con las longitudes
        temperaturas: array 2D con las temperaturas
        temp_min: temperatura mínima (default 4°C)
        temp_max: temperatura máxima (default 22°C)
    """
    # Crear máscara para el rango de temperatura
    mascara = (temperaturas >= temp_min) & (temperaturas <= temp_max)
    
    # Crear figura
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Crear mapa de temperatura
    im = ax.contourf(longitudes, latitudes, temperaturas, 
                     levels=20, cmap='RdYlBu_r', alpha=0.7)
    
    # Resaltar área de interés (4-22°C)
    contour = ax.contour(longitudes, latitudes, mascara.astype(int), 
                         levels=[0.5], colors='black', linewidths=2)
    ax.clabel(contour, inline=True, fontsize=10, fmt='Área 4-22°C')
    
    # Configurar el mapa
    plt.colorbar(im, ax=ax, label='Temperatura (°C)')
    ax.set_xlabel('Longitud')
    ax.set_ylabel('Latitud')
    ax.set_title('Mapa de temperaturas máximas promediadas (5-6 Oct 2022)\n' + 
                 f'Área resaltada: {temp_min}°C - {temp_max}°C')
    ax.grid(True, alpha=0.3)
    
    # Calcular área
    area_total = np.sum(mascara)
    porcentaje = (area_total / mascara.size) * 100
    
    print(f"\nEstadísticas del área analizada:")
    print(f"Píxeles en rango {temp_min}-{temp_max}°C: {area_total}")
    print(f"Porcentaje del área total: {porcentaje:.2f}%")
    print(f"Temperatura mínima global: {np.min(temperaturas):.2f}°C")
    print(f"Temperatura máxima global: {np.max(temperaturas):.2f}°C")
    print(f"Temperatura media: {np.mean(temperaturas):.2f}°C")
    
    plt.tight_layout()
    plt.savefig('mapa_temperaturas_covid19.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return mascara


# ============================================================
# EJEMPLO DE USO (con datos sintéticos)
# ============================================================

# Generar datos de ejemplo (reemplazar con datos reales de ERA5-Land)
lat = np.linspace(35, 70, 100)  # Europa aproximadamente
lon = np.linspace(-10, 40, 120)
LON, LAT = np.meshgrid(lon, lat)

# Simular temperaturas (reemplazar con datos reales)
np.random.seed(42)
temp_dia5 = 13 + 8 * np.sin(LAT * np.pi / 180) + np.random.randn(*LAT.shape) * 2
temp_dia6 = 14 + 8 * np.sin(LAT * np.pi / 180) + np.random.randn(*LAT.shape) * 2

# Calcular temperatura máxima promediada
temp_max_prom = calcular_temperatura_maxima_promedio(temp_dia5, temp_dia6)

print("=" * 60)
print("EJERCICIO 2.1: Análisis de temperaturas COVID-19")
print("=" * 60)
print("\na) Temperatura máxima promediada para el 5-6 de octubre:")
print(f"   Temperatura máxima promediada: {np.max(temp_max_prom):.2f}°C")
print(f"   (Valor aproximado con datos sintéticos)")

print("\nb) Mapa del área con temperaturas entre 4°C y 22°C:")
# Crear el mapa
mascara = crear_mapa_temperaturas(lat, lon, temp_max_prom, temp_min=4, temp_max=22)


# ============================================================
# CÓDIGO PARA TRABAJAR CON DATOS REALES DE ERA5-Land
# ============================================================

"""
Para usar datos reales de ERA5-Land:

1. Instalar paquetes necesarios:
   pip install cdsapi xarray netCDF4

2. Descargar datos de ERA5-Land desde Copernicus:

import cdsapi

c = cdsapi.Client()

c.retrieve(
    'reanalysis-era5-land',
    {
        'variable': '2m_temperature',
        'year': '2022',
        'month': '10',
        'day': ['05', '06'],
        'time': [f'{h:02d}:00' for h in range(24)],
        'area': [70, -10, 35, 40],  # Norte, Oeste, Sur, Este (Europa)
        'format': 'netcdf',
    },
    'temperatura_europa_oct2022.nc')

3. Procesar los datos:

import xarray as xr

# Cargar datos
ds = xr.open_dataset('temperatura_europa_oct2022.nc')

# Convertir de Kelvin a Celsius
temp_celsius = ds['t2m'] - 273.15

# Separar días
temp_dia5 = temp_celsius.sel(time='2022-10-05')
temp_dia6 = temp_celsius.sel(time='2022-10-06')

# Usar las funciones anteriores con estos datos
"""