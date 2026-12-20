from pathlib import Path
import json

import pandas as pd


# Archivos de resultados
ruta_resultados = Path("resultados")
ruta_dashboard = Path("dashboard/Dashboard.html")

archivos = [
    ruta_resultados / "calidad.json",
    ruta_resultados / "segmentos.csv",
    ruta_resultados / "metricas.csv",
    ruta_resultados / "auditoria.csv",
    ruta_dashboard,
]

for archivo in archivos:
    assert archivo.exists(), f"No existe el archivo {archivo}"


# Carga de resultados
calidad = json.loads(
    (ruta_resultados / "calidad.json").read_text(encoding="utf-8")
)

segmentos = pd.read_csv(ruta_resultados / "segmentos.csv")
metricas = pd.read_csv(ruta_resultados / "metricas.csv")
auditoria = pd.read_csv(ruta_resultados / "auditoria.csv")


# Comprobaciones de los segmentos
assert segmentos["n"].sum() == calidad["CLIENTS"]["filas"]

assert (
    segmentos.loc[
        segmentos["tarjeta"] == "Con registros", "n"
    ].sum()
    == calidad["ids_tarjeta"] - calidad["sin_ficha"]
)

assert (segmentos["m"] <= segmentos["n"]).all()
assert (segmentos["m"] >= 0).all()


# Comprobaciones de métricas
assert len(metricas) == 6
assert metricas["AP"].between(0, 1).all()
assert metricas.groupby("particion")["modelo"].nunique().eq(3).all()


# Comprobaciones de auditoría
metricas_prueba = metricas[metricas["particion"] == "prueba"]

assert not metricas_prueba.empty

assert (
    auditoria.groupby("campo")["n"].sum()
    == metricas_prueba["n"].iloc[0]
).all()

assert (
    auditoria.groupby("campo")["cupo"].sum()
    == metricas_prueba["cupo"].iloc[0]
).all()


# Comprobar el dashboard
contenido_dashboard = ruta_dashboard.read_text(encoding="utf-8")

assert "DATOS_JSON" not in contenido_dashboard


print("Verificación completada correctamente")
