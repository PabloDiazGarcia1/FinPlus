"""Prepara los resultados del análisis exploratorio y actualiza el dashboard."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "procesado" / "muestra"
RESULTS_PATH = ROOT / "resultados"
PANEL_PATH = ROOT / "src" / "panel.html"
DASHBOARD_PATH = ROOT / "dashboard" / "Dashboard.html"

# El ETL debe haber generado previamente el CSV de clientes.
archivos_clientes = sorted(DATA_PATH.glob("*.csv"))
if not archivos_clientes:
    raise FileNotFoundError(
        f"No se encontraron CSV de clientes en {DATA_PATH}. Ejecuta primero el ETL."
    )
if not PANEL_PATH.is_file():
    raise FileNotFoundError(f"No se encuentra la plantilla del dashboard: {PANEL_PATH}")

RESULTS_PATH.mkdir(parents=True, exist_ok=True)
DASHBOARD_PATH.parent.mkdir(parents=True, exist_ok=True)
clientes_df = pd.read_csv(archivos_clientes[0])

# Variables utilizadas para comparar los perfiles de clientes.
clientes_df["producto"] = clientes_df["NAME_PRODUCT_TYPE"].astype(str).str.replace(
    "PRODUCT ", "Producto ", regex=False
)
clientes_df["canal"] = clientes_df["DIGITAL_CLIENT"].map({1: "Digital", 0: "Otros"})
clientes_df["tarjeta"] = clientes_df["cobertura"].map(
    {1: "Con registros", 0: "Sin registros"}
)
clientes_df["edad"] = pd.cut(
    clientes_df["AGE_IN_YEARS"],
    [0, 30, 40, 50, 60, 120],
    right=False,
    labels=["<30", "30–39", "40–49", "50–59", "60+"],
)
clientes_df["importe"] = pd.cut(
    clientes_df["AMOUNT_PRODUCT"],
    [0, 3000, 6000, 9000, 12000, float("inf")],
    right=False,
    labels=["<3.000", "3.000–<6.000", "6.000–<9.000", "9.000–<12.000", "≥12.000"],
)
clientes_df["marca"] = clientes_df["NON_COMPLIANT_CONTRACT"].fillna(0).astype(int)

dimensiones = ["producto", "canal", "tarjeta", "edad", "importe"]
segmentos_df = (
    clientes_df.groupby(dimensiones, observed=True)
    .agg(
        n=("marca", "size"),
        m=("marca", "sum"),
        eur=("AMOUNT_PRODUCT", "sum"),
        saldo=("saldo_medio", "sum"),
        pago=("pago_medio", "sum"),
    )
    .reset_index()
)

# Comprobaciones básicas de la agregación.
assert segmentos_df["n"].sum() == len(clientes_df)
assert segmentos_df["m"].sum() == clientes_df["marca"].sum()
segmentos_df.to_csv(RESULTS_PATH / "segmentos.csv", index=False)
clientes_df.describe().T.to_csv(RESULTS_PATH / "distribuciones.csv")

perfiles = []
for dimension in dimensiones:
    perfil_df = (
        clientes_df.groupby(dimension, observed=True)
        .agg(
            n=("marca", "size"),
            marcas=("marca", "sum"),
            tasa=("marca", "mean"),
            cobertura=("cobertura", "mean"),
            media=("AMOUNT_PRODUCT", "mean"),
            mediana=("AMOUNT_PRODUCT", "median"),
            saldo=("saldo_medio", "mean"),
            pago=("pago_medio", "mean"),
        )
        .rename_axis("segmento")
        .reset_index()
        .assign(campo=dimension)
    )
    perfiles.append(perfil_df)

pd.concat(perfiles, ignore_index=True).to_csv(RESULTS_PATH / "perfil.csv", index=False)

# El dashboard se guarda en la misma ubicación que utiliza el repositorio.
plantilla = PANEL_PATH.read_text(encoding="utf-8")
if "DATOS_JSON" not in plantilla:
    raise ValueError("La plantilla del dashboard no contiene el marcador DATOS_JSON.")
DASHBOARD_PATH.write_text(
    plantilla.replace("DATOS_JSON", segmentos_df.to_json(orient="records")),
    encoding="utf-8",
)
print(f"Análisis exploratorio completado. Dashboard generado en {DASHBOARD_PATH}")