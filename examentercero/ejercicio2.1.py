import numpy as np
import matplotlib.pyplot as plt
import xarray as xr

# ============================================================
# CARGAR DATOS ERA5-Land
# ============================================================

# Cargar el dataset de ERA5-Land
ds = xr.open_dataset("temperatura_europa_oct2022.nc")

# Convertir de Kelvin a Celsius
temp = ds["t2m"] - 273.15

# Extraer datos de los días 5 y 6 de octubre
temp_dia5 = temp.sel(time="2022-10-05").values
temp_dia6 = temp.sel(time="2022-10-06").values

# Extraer coordenadas
latitudes = ds["latitude"].values
longitudes = ds["longitude"].values


# ============================================================
# PARTE A: Temperatura máxima promediada (5-6 octubre 2022)
# ============================================================

def calcular_temperatura_maxima_promedio(temperaturas_dia5, temperaturas_dia6):
    """
    Calcula la temperatura máxima promediada entre dos días
    
    Args:
        temperaturas_dia5: array con temperaturas del 5 de octubre (puede ser 3D: tiempo, lat, lon)
        temperaturas_dia6: array con temperaturas del 6 de octubre (puede ser 3D: tiempo, lat, lon)
    
    Returns:
        temp_max_promedio: array 2D con la temperatura máxima promediada
    """
    # Si hay dimensión temporal (múltiples horas), obtener la máxima de cada día
    if temperaturas_dia5.ndim == 3:
        max_dia5 = np.max(temperaturas_dia5, axis=0)
    else:
        max_dia5 = temperaturas_dia5
    
    if temperaturas_dia6.ndim == 3:
        max_dia6 = np.max(temperaturas_dia6, axis=0)
    else:
        max_dia6 = temperaturas_dia6
    
    # Promediar las temperaturas máximas
    temp_max_promedio = (max_dia5 + max_dia6) / 2
    
    return temp_max_promedio


# Calcular temperatura máxima promediada
temp_max_prom = calcular_temperatura_maxima_promedio(temp_dia5, temp_dia6)

print("=" * 70)
print("EJERCICIO 2.1: Análisis de temperaturas COVID-19 en Europa")
print("=" * 70)
print("\na) ¿Cuál fue la temperatura máxima promediada para esos dos días?")
print(f"   Temperatura máxima promediada: {np.max(temp_max_prom):.2f}°C")
print(f"   Ubicación: Lat {latitudes[np.unravel_index(np.argmax(temp_max_prom), temp_max_prom.shape)[0]]:.2f}°, "
      f"Lon {longitudes[np.unravel_index(np.argmax(temp_max_prom), temp_max_prom.shape)[1]]:.2f}°")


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
    
    # Crear meshgrid para el contorno
    LON, LAT = np.meshgrid(longitudes, latitudes)
    
    # Crear figura con mayor tamaño
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Crear mapa de temperatura con contornos rellenos
    levels = np.linspace(np.min(temperaturas), np.max(temperaturas), 30)
    im = ax.contourf(LON, LAT, temperaturas, 
                     levels=levels, cmap='RdYlBu_r', extend='both')
    
    # Añadir contornos de línea para mejor visualización
    contours = ax.contour(LON, LAT, temperaturas, 
                          levels=10, colors='black', alpha=0.3, linewidths=0.5)
    
    # Resaltar área de interés (4-22°C) con borde grueso
    mascara_contour = ax.contour(LON, LAT, mascara.astype(float), 
                                 levels=[0.5], colors='darkgreen', 
                                 linewidths=3, linestyles='solid')
    ax.clabel(mascara_contour, inline=True, fontsize=12, 
              fmt=f'Área {temp_min}°C - {temp_max}°C', 
              inline_spacing=15)
    
    # Configurar barra de color
    cbar = plt.colorbar(im, ax=ax, label='Temperatura (°C)', 
                        orientation='vertical', pad=0.02, shrink=0.8)
    cbar.ax.tick_params(labelsize=10)
    
    # Configurar ejes
    ax.set_xlabel('Longitud (°E)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Latitud (°N)', fontsize=12, fontweight='bold')
    ax.set_title('Mapa de temperaturas máximas promediadas\n' + 
                 'Europa: 5-6 Octubre 2022 (ERA5-Land)\n' + 
                 f'Área resaltada: {temp_min}°C - {temp_max}°C',
                 fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.4, linestyle='--', linewidth=0.5)
    
    # Mejorar apariencia
    ax.set_aspect('auto')
    
    # Calcular estadísticas del área
    area_total_pixeles = np.sum(mascara)
    porcentaje = (area_total_pixeles / mascara.size) * 100
    
    # Calcular área aproximada en km² (aproximación)
    # Resolución típica de ERA5-Land es ~9km
    resolucion_km = 9
    area_km2 = area_total_pixeles * (resolucion_km ** 2)
    
    print("\n" + "=" * 70)
    print("b) Mapa del área que registró entre 4 y 22°C:")
    print("=" * 70)
    print(f"\nEstadísticas del área analizada:")
    print(f"  • Píxeles en rango {temp_min}-{temp_max}°C: {area_total_pixeles:,}")
    print(f"  • Porcentaje del área total: {porcentaje:.2f}%")
    print(f"  • Área aproximada: {area_km2:,.0f} km²")
    print(f"\nEstadísticas de temperatura global:")
    print(f"  • Temperatura mínima: {np.min(temperaturas):.2f}°C")
    print(f"  • Temperatura máxima: {np.max(temperaturas):.2f}°C")
    print(f"  • Temperatura media: {np.mean(temperaturas):.2f}°C")
    print(f"  • Desviación estándar: {np.std(temperaturas):.2f}°C")
    print(f"\nEstadísticas del área de interés ({temp_min}-{temp_max}°C):")
    temp_area = temperaturas[mascara]
    print(f"  • Temperatura media en área: {np.mean(temp_area):.2f}°C")
    print(f"  • Temperatura min en área: {np.min(temp_area):.2f}°C")
    print(f"  • Temperatura max en área: {np.max(temp_area):.2f}°C")
    
    plt.tight_layout()
    plt.savefig('mapa_temperaturas_covid19.png', dpi=300, bbox_inches='tight')
    print(f"\n✓ Mapa guardado como 'mapa_temperaturas_covid19.png'")
    plt.show()
    
    return mascara


# Crear el mapa
print("\nGenerando mapa...")
mascara = crear_mapa_temperaturas(latitudes, longitudes, temp_max_prom, 
                                  temp_min=4, temp_max=22)

print("\n" + "=" * 70)
print("ANÁLISIS COMPLETADO")
print("=" * 70)




