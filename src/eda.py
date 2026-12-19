from pathlib import Path

import pandas as pd

# leer la muestra generada en el proceso ETL
DATA_PATH = Path("procesado/muestra")
RESULTS_PATH = Path("resultados")
clientes_df = pd.read_csv(next(DATA_PATH.glob("*.csv")))

# crear variables para facilitar el análisis por segmentos
clientes_df["producto"] = clientes_df.NAME_PRODUCT_TYPE.str.replace(
    "PRODUCT ", "Producto "
)
clientes_df["canal"] = clientes_df.DIGITAL_CLIENT.map({1: "Digital", 0: "Otros"})
clientes_df["tarjeta"] = clientes_df.cobertura.map(
    {1: "Con registros", 0: "Sin registros"}
)
clientes_df["edad"] = pd.cut(
    clientes_df.AGE_IN_YEARS,
    [0, 30, 40, 50, 60, 120],
    right=False,
    labels=["<30", "30–39", "40–49", "50–59", "60+"]
)
clientes_df["importe"] = pd.cut(
    clientes_df.AMOUNT_PRODUCT,
    [0, 3000, 6000, 9000, 12000, float("inf")],
    right=False,
    labels=["<3.000", "3.000–<6.000", "6.000–<9.000", "9.000–<12.000", "≥12.000"]
)
clientes_df["marca"] = clientes_df.NON_COMPLIANT_CONTRACT.astype(int)

# definir las dimensiones y calcular los indicadores agrupados
DIMENSIONS = ["producto", "canal", "tarjeta", "edad", "importe"]
segmentos_df = (clientes_df.groupby(DIMENSIONS, observed=True)
    .agg(
        n=("marca", "size"),
        m=("marca", "sum"),
        eur=("AMOUNT_PRODUCT", "sum"),
        saldo=("saldo_medio", "sum"),
        pago=("pago_medio", "sum")
    ).reset_index())

# comprobar que la agregación conserva todos los clientes y las marcas
assert segmentos_df.n.sum() == len(clientes_df)
assert segmentos_df.m.sum() == clientes_df.marca.sum()
segmentos_df.to_csv(RESULTS_PATH / "segmentos.csv", index=False)

# estadísticos descriptivos de las variables numéricas
clientes_df.describe().T.to_csv(RESULTS_PATH / "distribuciones.csv")

# calcular perfiles para cada dimensión
perfiles = []
for dimension in DIMENSIONS:
    perfil_df = (clientes_df.groupby(dimension, observed=True)
        .agg(
            n=("marca", "size"),
            marcas=("marca", "sum"),
            tasa=("marca", "mean"),
            cobertura=("cobertura", "mean"),
            media=("AMOUNT_PRODUCT", "mean"),
            mediana=("AMOUNT_PRODUCT", "median"),
            saldo=("saldo_medio", "mean"),
            pago=("pago_medio", "mean")
        ))
    perfil_df = (perfil_df.rename_axis("segmento").reset_index()
        .assign(campo=dimension))
    perfiles.append(perfil_df)

pd.concat(perfiles).to_csv(RESULTS_PATH / "perfil.csv", index=False)

# actualizar el dashboard con los datos agregados
panel_html = Path("src/panel.html").read_text()
Path("Dashboard.html").write_text(
    panel_html.replace("DATOS_JSON", segmentos_df.to_json(orient="records"))
)