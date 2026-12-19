from pathlib import Path
import json

from pyspark.sql import SparkSession, functions as F

# Crear la sesión de Spark
spark = (SparkSession.builder
         .master("local[2]")
         .appName("FinPlus")
         .config("spark.sql.shuffle.partitions", "12")
         .config("spark.ui.enabled", "false")
         .getOrCreate())

sc = spark.sparkContext
sc.setLogLevel("ERROR")

# Definir rutas y variables principales
OUT_PATH = Path("resultados")
OUT_PATH.mkdir(exist_ok=True)
KEY = "CLIENT_ID"
TARGET = "NON_COMPLIANT_CONTRACT"
quality = {}


def read_data(name, spec, string_columns):
    """Lee un CSV con el esquema definido y registra controles básicos."""
    columns = Path(f"src/{spec}.txt").read_text().strip().split(",")
    schema = ", ".join(
        f"{column} {'STRING' if column in string_columns.split() else 'DOUBLE'}"
        for column in columns
    )

    df = (spark.read
          .csv(f"datos/{name}.csv", schema=schema, header=True,
               enforceSchema=False, mode="FAILFAST")
          .cache())

    quality[name] = {
        "filas": df.count(),
        "nulos": df.agg(*[
            F.count(F.when(F.col(column).isNull(), 1)).alias(column)
            for column in columns
        ]).first().asDict()
    }

    assert df.filter(
        "CLIENT_ID is null or trim(CLIENT_ID)='' "
        "or CURRENCY is null or CURRENCY <> 'euros'"
    ).count() == 0

    return df


# Leer los dos ficheros principales
clientes_df = read_data(
    "CLIENTS", "clientes",
    "CLIENT_ID NAME_PRODUCT_TYPE GENDER EDUCATION MARITAL_STATUS "
    "HOME_SITUATION OWN_INSURANCE_CAR OCCUPATION HOME_OWNER "
    "EMPLOYER_ORGANIZATION_TYPE CURRENCY"
)

tarjetas_df = read_data(
    "BEHAVIOURAL", "tarjetas", "CONTRACT_ID CLIENT_ID DATE CURRENCY"
)

# Comprobar la unicidad de los clientes y los valores principales
assert clientes_df.select(KEY).distinct().count() == clientes_df.count()
assert clientes_df.filter(
    f"{TARGET} is null or {TARGET} not in (0,1) "
    "or DIGITAL_CLIENT is null or DIGITAL_CLIENT not in (0,1) "
    "or NAME_PRODUCT_TYPE is null "
    "or NAME_PRODUCT_TYPE not in ('PRODUCT 1','PRODUCT 2') "
    "or AMOUNT_PRODUCT is null or AMOUNT_PRODUCT <= 0"
).count() == 0

# Preparar las fechas y el saldo de las tarjetas
tarjetas_df = (tarjetas_df
    .withColumnRenamed("CREDICT_CARD_BALANCE", "saldo")
    .withColumn("fecha", F.to_date("DATE", "yyyy-MM-dd")))

assert tarjetas_df.filter("fecha is null or CONTRACT_ID is null").count() == 0
assert tarjetas_df.select(KEY, "CONTRACT_ID", "fecha").distinct().count() == tarjetas_df.count()

# Registrar indicadores de calidad del fichero de comportamiento
quality.update(tarjetas_df.selectExpr(
    "count(distinct CONTRACT_ID) contratos",
    "count(distinct fecha) fechas",
    "min(fecha) inicio",
    "max(fecha) fin",
    "count_if(saldo<0) saldo_negativo",
    "count_if(CREDIT_CARD_LIMIT=0) limite_cero",
    "count_if(abs(CREDIT_CARD_DRAWINGS-CREDIT_CARD_DRAWINGS_ATM-"
    "CREDIT_CARD_DRAWINGS_POS-CREDIT_CARD_DRAWINGS_OTHER)>0.020001) descuadres"
).first().asDict())

quality["contratos_compartidos"] = (
    tarjetas_df.groupBy("CONTRACT_ID")
    .agg(F.countDistinct(KEY).alias("n"))
    .filter("n>1").count()
)

# Agrupar los registros de tarjetas por cliente
tarjetas_agg_df = (tarjetas_df.groupBy(KEY).agg(
    F.count("*").alias("registros"),
    F.countDistinct("CONTRACT_ID").alias("contratos"),
    F.avg("saldo").alias("saldo_medio"),
    F.avg("CREDIT_CARD_PAYMENT").alias("pago_medio"),
    F.min("fecha").alias("primera"),
    F.max("fecha").alias("ultima")
).cache())

quality["ids_tarjeta"] = tarjetas_agg_df.count()
quality["sin_ficha"] = tarjetas_agg_df.join(
    clientes_df, KEY, "left_anti"
).count()

# Unir la información de clientes con los indicadores de tarjetas
clientes_completo_df = (clientes_df.join(tarjetas_agg_df, KEY, "left")
    .withColumn("cobertura", F.col("registros").isNotNull().cast("int")))

assert clientes_completo_df.count() == clientes_df.count()

# Guardar los resultados en formato Parquet
clientes_completo_df.write.mode("overwrite").parquet("procesado/clientes")
tarjetas_agg_df.write.mode("overwrite").parquet("procesado/tarjetas")

# Exportar una muestra agregada sin identificadores personales
# El orden estable permite reproducir la exportación.
columns = [
    TARGET, "NAME_PRODUCT_TYPE", "DIGITAL_CLIENT", "AGE_IN_YEARS", "GENDER",
    "AMOUNT_PRODUCT", "INSTALLMENT", "TOTAL_INCOME", "NUM_PREVIOUS_LOAN_APP",
    "NUM_STATUS_DENIED", "NUM_STATUS_AUTHORIZED", "LOAN_CREDIT_GRANTED_MAX",
    "cobertura", "saldo_medio", "pago_medio", "registros"
]

(clientes_completo_df.orderBy(KEY).select(*columns).coalesce(1)
 .write.mode("overwrite").csv("procesado/muestra", header=True))

(OUT_PATH / "calidad.json").write_text(
    json.dumps(quality, default=str, indent=2)
)

spark.stop()
