# Arquitectura de FinPlus

El proceso trabaja por lotes. La entrada es una entrega cerrada de dos CSV. No hace falta mantener servicios de streaming ni una base de datos en línea.

```mermaid
flowchart TD
    C["CLIENTS.csv"] --> V["Validar esquema y claves en Spark"]
    B["BEHAVIOURAL.csv"] --> T["Validar fechas y contratos"]
    T --> G["Agregar tarjetas por cliente"]
    G --> J["Unión izquierda por CLIENT_ID"]
    V --> J
    J --> P["Parquet local y CSV sin ID"]
    P --> E["EDA y segmentos"]
    P --> M["Comparación de modelos"]
    E --> D["Dashboard HTML"]
    E --> A["Verificar resultados"]
    M --> A
    D --> A
    A --> N["Notebook y revisión del equipo"]
```

## Decisiones de diseño

1. **Entrada.** En src/etl.py contrastamos ambas cabeceras con src/clientes.txt y src/tarjetas.txt. Exigimos tipos compatibles, euros, claves válidas y etiquetas binarias. Conservamos las incidencias de calidad en resultados/calidad.json.
2. **Granularidad.** CLIENTS aporta una fila por cliente. BEHAVIOURAL aporta 1.724.854 observaciones en 46.317 contratos. Antes de unir agrupamos por cliente y calculamos recuentos, fechas y medias. Así preservamos los 162.977 clientes sin duplicar la marca. Dejamos sin saldo observado las 116.931 fichas sin coincidencia.
3. **Almacenamiento.** PySpark usa dos hilos locales y 12 particiones de intercambio. Escribimos Parquet en procesado/clientes y procesado/tarjetas para conservar tipos y permitir lecturas parciales. La exportación ordenada de procesado/muestra contiene la cartera completa sin el ID. Usar un solo CSV facilita la lectura local y limita el escalado. Con mayor volumen convendría mantener Parquet particionado.
4. **Consumo.** src/eda.py genera distribuciones, perfiles, segmentos y dashboard/Dashboard.html. src/modelo.py utiliza la misma población y produce métricas, selección, importancia y auditoría. Los registros individuales nunca se insertan en el panel.
5. **Control.** src/run_pipeline.py ejecuta las etapas en orden y se detiene si falla una. src/verificar.py contrasta los agregados con los recuentos de entrada. Tras un fallo pueden quedar resultados antiguos en disco. Revisamos el mensaje final antes de usar los archivos.

## Ejecución y almacenamiento compartido

La imagen usa Python 3.12 sobre Debian Trixie y Java 21. Compose monta datos en modo de lectura y permite escribir en procesado, resultados y dashboard. La plantilla del panel reside en src/panel.html y se incluye en la imagen. Si cambia el código, reconstruimos la imagen. Mantenemos en Git el código, el panel agregado y la documentación. Las fuentes y los intermedios individuales permanecen en el entorno autorizado.