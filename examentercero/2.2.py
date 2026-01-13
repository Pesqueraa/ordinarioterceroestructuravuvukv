import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# =====================================================
# 1. ABRIR EL ARCHIVO ERA5-Land (MISMA CARPETA)
# =====================================================
file_path = "ERA5_LAND_2mT_TMax_dailyvalue_EU_2022-10 (1).nc"
ds = xr.open_dataset(file_path)

# =====================================================
# 2. SELECCIONAR 5 Y 6 DE OCTUBRE DE 2022
# =====================================================
tmax = ds["mx2t"].sel(time=slice("2022-10-05", "2022-10-06"))

# Convertir de Kelvin a Celsius
tmax_c = tmax - 273.15

# =====================================================
# 3. TEMPERATURA MÁXIMA MEDIA DE LOS DOS DÍAS
# =====================================================
tmax_mean = tmax_c.mean(dim="time")

print("Temperatura máxima media (5–6 octubre 2022)")
print(f"Mín: {float(tmax_mean.min()):.2f} °C")
print(f"Máx: {float(tmax_mean.max()):.2f} °C")

# =====================================================
# 4. FILTRAR ENTRE 4 Y 22 °C
# =====================================================
tmax_filtered = tmax_mean.where(
    (tmax_mean >= 4) & (tmax_mean <= 22)
)

# =====================================================
# 5. CREAR EL MAPA Y GUARDARLO EN PNG
# =====================================================
fig = plt.figure(figsize=(10, 8))
ax = plt.axes(projection=ccrs.PlateCarree())

ax.set_extent([-25, 45, 30, 72], crs=ccrs.PlateCarree())

ax.add_feature(cfeature.COASTLINE)
ax.add_feature(cfeature.BORDERS, linestyle=":")
ax.add_feature(cfeature.LAND, facecolor="lightgray")
ax.add_feature(cfeature.OCEAN, facecolor="white")

tmax_filtered.plot(
    ax=ax,
    transform=ccrs.PlateCarree(),
    cmap="coolwarm",
    cbar_kwargs={"label": "Temperatura máxima media (°C)"}
)

ax.set_title(
    "Temperatura máxima media (5–6 octubre 2022)\nZonas entre 4 y 22 °C",
    fontsize=12
)

# =====================================================
# 6. GUARDAR FIGURA
# =====================================================
plt.tight_layout()
plt.savefig("mapa_tmax_5_6_octubre_2022.png", dpi=300)
plt.close()

print("Mapa guardado como: mapa_tmax_5_6_octubre_2022.png")
