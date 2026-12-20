from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "resultados"
SEMILLA = 42
OBJETIVO = "NON_COMPLIANT_CONTRACT"
VARIABLES = [
    "AMOUNT_PRODUCT", "INSTALLMENT", "TOTAL_INCOME", "NUM_PREVIOUS_LOAN_APP",
    "NUM_STATUS_DENIED", "NUM_STATUS_AUTHORIZED", "LOAN_CREDIT_GRANTED_MAX",
]
GRUPOS = ["GENDER", "NAME_PRODUCT_TYPE", "cobertura"]


def cargar_datos():
    archivos = sorted((RAIZ / "procesado" / "muestra").glob("*.csv"))
    if not archivos:
        raise FileNotFoundError("Falta procesado/muestra/*.csv. Ejecuta primero src/etl.py.")
    datos = pd.concat([pd.read_csv(ruta) for ruta in archivos], ignore_index=True)
    faltan = set(VARIABLES + GRUPOS + [OBJETIVO]) - set(datos.columns)
    if faltan:
        raise ValueError(f"Faltan columnas de la ETL: {sorted(faltan)}")
    if set(datos[OBJETIVO].unique()) != {0, 1}:
        raise ValueError("La etiqueta debe contener las clases 0 y 1 sin nulos.")
    if not datos.NAME_PRODUCT_TYPE.isin(["PRODUCT 1", "PRODUCT 2"]).all():
        raise ValueError("Revisa las categorías de producto.")
    x = datos[VARIABLES].copy()
    x["producto2"] = (datos.NAME_PRODUCT_TYPE == "PRODUCT 2").astype(int)
    return datos, x, datos[OBJETIVO].astype(int)


def crear_modelos():
    return {
        "Constante": DummyClassifier(strategy="prior"),
        "Logística": make_pipeline(
            SimpleImputer(strategy="median", add_indicator=True),
            StandardScaler(),
            LogisticRegression(max_iter=500),
        ),
        "Boosting": HistGradientBoostingClassifier(
            max_iter=120, max_leaf_nodes=15, learning_rate=0.07,
            early_stopping=False, random_state=SEMILLA,
        ),
    }


def seleccionar(probabilidades):
    cupo = int(np.ceil(len(probabilidades) * 0.10))
    return np.argsort(-probabilidades, kind="stable")[:cupo]


def evaluar(nombre, particion, reales, prob):
    elegidos = reales[seleccionar(prob)]
    return dict(
        modelo=nombre, particion=particion, n=len(reales), positivos=reales.sum(),
        AP=average_precision_score(reales, prob), AUC=roc_auc_score(reales, prob),
        Brier=brier_score_loss(reales, prob), cupo=len(elegidos),
        aciertos=elegidos.sum(), precision10=elegidos.mean(),
        recall10=elegidos.sum() / reales.sum(), lift=elegidos.mean() / reales.mean(),
    )


def intervalo_ap(reales, prob):
    rng = np.random.default_rng(SEMILLA)
    valores = []
    for _ in range(300):
        indices = rng.integers(len(reales), size=len(reales))
        valores.append(average_precision_score(reales[indices], prob[indices]))
    return np.quantile(valores, [0.025, 0.975])


def auditar(grupos, reales, prob):
    tabla = grupos.reset_index(drop=True).copy()
    tabla["y"] = reales
    tabla["seleccion"] = 0
    tabla.loc[seleccionar(prob), "seleccion"] = 1
    tabla["tp"] = tabla.y * tabla.seleccion
    resumen = []
    for campo in GRUPOS:
        grupo = tabla.groupby(campo, dropna=False).agg(
            n=("y", "size"), positivos=("y", "sum"),
            cupo=("seleccion", "sum"), tp=("tp", "sum"),
        )
        grupo["recall"] = grupo.tp / grupo.positivos
        grupo["precision"] = grupo.tp / grupo.cupo
        resumen.append(grupo.rename_axis("grupo").reset_index().assign(campo=campo))
    return pd.concat(resumen)


def main():
    datos, x, y = cargar_datos()
    desarrollo, prueba = train_test_split(
        datos.index, test_size=0.2, stratify=y, random_state=SEMILLA
    )
    entrenamiento, validacion = train_test_split(
        desarrollo, test_size=0.25, stratify=y.loc[desarrollo], random_state=SEMILLA
    )
    modelos = crear_modelos()
    filas = []
    for nombre, modelo in modelos.items():
        modelo.fit(x.loc[entrenamiento], y.loc[entrenamiento])
        prob = modelo.predict_proba(x.loc[validacion])[:, 1]
        filas.append(evaluar(nombre, "validacion", y.loc[validacion].to_numpy(), prob))

    mejor = max(filas, key=lambda fila: fila["AP"])["modelo"]
    reales = y.loc[prueba].to_numpy()
    predicciones = {}
    for nombre, modelo in modelos.items():
        predicciones[nombre] = modelo.predict_proba(x.loc[prueba])[:, 1]
        filas.append(evaluar(nombre, "prueba", reales, predicciones[nombre]))

    prob = predicciones[mejor]
    intervalo = intervalo_ap(reales, prob)
    importancia = permutation_importance(
        modelos[mejor], x.loc[prueba], y.loc[prueba],
        scoring="average_precision", n_repeats=5, random_state=SEMILLA,
    )
    variables = pd.DataFrame({
        "variable": x.columns, "caida_AP": importancia.importances_mean,
        "desv": importancia.importances_std,
    }).sort_values("caida_AP", ascending=False)
    auditoria = auditar(datos.loc[prueba, GRUPOS], reales, prob)
    metricas = pd.DataFrame(filas)
    SALIDA.mkdir(exist_ok=True)
    metricas.to_csv(SALIDA / "metricas.csv", index=False)
    variables.to_csv(SALIDA / "importancia.csv", index=False)
    auditoria.to_csv(SALIDA / "auditoria.csv", index=False)
    resumen = f"{mejor}, entrenamiento {len(entrenamiento)}, IC 95% AP {intervalo}"
    (SALIDA / "seleccion.txt").write_text(resumen + "\n", encoding="utf-8")
    print(metricas.round(4).to_string(index=False))
    print(resumen)


if __name__ == "__main__":
    with threadpool_limits(limits=2, user_api="openmp"), threadpool_limits(limits=1, user_api="blas"):
        main()
