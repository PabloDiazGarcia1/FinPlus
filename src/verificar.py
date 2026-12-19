from pathlib import Path
import json

import pandas as pd

# Leer los resultados que se van a comprobar
RESULTS_PATH = Path("resultados")
quality = json.loads((RESULTS_PATH / "calidad.json").read_text())
segments_df = pd.read_csv(RESULTS_PATH / "segmentos.csv")
metrics_df = pd.read_csv(RESULTS_PATH / "metricas.csv")
audit_df = pd.read_csv(RESULTS_PATH / "auditoria.csv")

# Comprobar que los totales y las agrupaciones son coherentes
assert segments_df.n.sum() == quality["CLIENTS"]["filas"]
assert (
    segments_df.loc[segments_df.tarjeta == "Con registros", "n"].sum()
    == quality["ids_tarjeta"] - quality["sin_ficha"]
)
assert (segments_df.m <= segments_df.n).all()
assert (segments_df.m >= 0).all()

# Comprobar las métricas y las particiones de los modelos
assert len(metrics_df) == 6
assert metrics_df.AP.between(0, 1).all()
assert metrics_df.groupby("particion").modelo.nunique().eq(3).all()

test_metrics = metrics_df[metrics_df.particion == "prueba"]
assert audit_df.groupby("campo").n.sum().eq(test_metrics.n.iloc[0]).all()
assert audit_df.groupby("campo").cupo.sum().eq(test_metrics.cupo.iloc[0]).all()
assert "DATOS_JSON" not in Path("Dashboard.html").read_text()

print("Controles superados")
