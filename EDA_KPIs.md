# Exploración de la cartera y lectura del dashboard

**Alessandro Matos · Data Analyst**

## Población y tratamiento

Analizamos 162.977 fichas únicas. Para evitar que los clientes con más movimientos pesen más en los indicadores de cartera, primero calculamos el promedio de los registros de cada cliente. Solo 46.046 clientes tienen observaciones de tarjeta. Conservamos al resto y distinguimos la falta de cobertura de un saldo observado de cero.

El periodo del 08/12/2013 al 31/12/2021 corresponde a los registros de tarjeta. Carecemos de una fecha de referencia equivalente para la etiqueta contractual. Usamos «marca» para el valor 1 de NON_COMPLIANT_CONTRACT mientras se confirma su significado.

## Indicadores

Cada filtro redefine la población. N cuenta los clientes seleccionados y C aquellos con al menos un registro de tarjeta. Las cifras de la tabla corresponden a la cartera sin filtros.

| Indicador | Cálculo | Valor |
|---|---|---:|
| Clientes | N, suma de los recuentos de cada segmento | 162.977 |
| Marcas | M, número de etiquetas de valor 1 | 13.236 |
| Tasa de marca | 100 × M / N | 8,12 % |
| Con registros | 100 × C / N | 28,25 % |
| Importe medio | Suma de AMOUNT_PRODUCT / N | 7.193,39 € |
| Saldo medio | Suma de los saldos medios individuales observados / C | 862,63 € |

El panel redondea los importes al euro. Cuando C vale cero, el saldo muestra «Sin datos». Si N vale cero, pedimos ampliar la selección. Los porcentajes se recalculan a partir de recuentos para no promediar tasas de grupos de distinto tamaño.

## Qué muestran los seis gráficos

| Gráfico | Resultado observado | Interpretación |
|---|---|---|
| Clientes por producto | 147.470 del producto 1 y 15.507 del producto 2 | La media global depende sobre todo del producto 1. |
| Tasa por producto | 8,39 % frente a 5,55 % | La diferencia es de 2,84 puntos porcentuales. La composición de ambas carteras importa. |
| Tasa por edad | 11,54 % en menores de 30 y 4,93 % desde los 60 | El patrón es descriptivo. La edad queda fuera del modelo. |
| Tasa por importe | El máximo es 9,49 % entre 6.000 y menos de 9.000 € | A partir de 12.000 € baja al 5,96 %. La relación cambia según el tramo. |
| Cobertura por canal | 39,07 % en digital y 27,61 % en otros canales | Las tarjetas representan de forma desigual los canales. |
| Tasa según cobertura | 8,72 % con registros y 7,88 % sin ellos | Analizar solo las tarjetas excluiría 9.219 marcas. |

El importe mediano es de 6.162,37 €, inferior a la media. El máximo alcanza 48.486,20 €. Por producto, la mediana es de 6.480 € y 3.240 € respectivamente. Parte de las diferencias entre productos puede estar relacionada con su composición. No podemos atribuirles un efecto causal.

## Comprobación interactiva

Abre dashboard/Dashboard.html. Selecciona Producto 2 y comprueba que aparecen 15.507 clientes, 861 marcas y 4,75 % de cobertura. Añade el filtro «Sin registros» para comprobar que el saldo queda sin datos. Pulsa Restablecer para recuperar la cartera completa. Cada gráfico escala sus barras con su propio máximo. Compara los valores numéricos entre gráficos.

El intervalo de Wilson del 95 % para la tasa global va del 7,99 % al 8,26 %. Es una referencia bajo muestreo independiente. La tasa de esta cartera es conocida. El intervalo no corrige sesgos de selección ni errores de codificación. Conviene revisar la base de cada filtro, especialmente si el panel avisa de menos de 100 fichas.

Fuentes de comprobación tras ejecutar el proceso localmente: resultados/perfil.csv, resultados/distribuciones.csv, resultados/segmentos.csv y resultados/calidad.json.