# Modelización y evaluación de FinPlus

**Eduardo Caicedo · Data Scientist**  
Responsable de modelos predictivos y evaluación

## Objetivo y alcance

¿Podemos localizar más contratos marcados si solo tenemos capacidad para revisar el 10 % de las fichas? Para responder, planteamos una clasificación binaria y ordenamos los clientes según la probabilidad estimada de que su etiqueta sea 1. El cupo del 10 % es un escenario de trabajo que el comité tendría que confirmar.

Usamos una fila por cliente. De los 162.977 clientes, 13.236 tienen un 1 en `NON_COMPLIANT_CONTRACT` (8,12 %). Interpretamos ese valor como posible incumplimiento por el nombre del campo. El diccionario vincula la etiqueta al cumplimiento contractual, pero falta confirmar la codificación y el periodo de referencia. El ejercicio mide la capacidad de identificar marcas en la muestra disponible. Para predecir incumplimientos futuros necesitaríamos fechas de corte y de observación del resultado.

## Datos y validación

Incluimos el tipo de producto, el importe, la cuota, los ingresos, el número de solicitudes previas, las denegaciones, las autorizaciones y el máximo de crédito concedido anteriormente. Suponemos que los antecedentes se conocen al evaluar el contrato. Debemos comprobarlo porque una actualización posterior podría introducir información del resultado.

Excluimos identificadores, puntuaciones internas y movimientos de tarjeta. Desconocemos cuándo se calcularon las puntuaciones y solo disponemos de registros de tarjeta para el 28,25 % de la cartera. Reservamos género y cobertura de tarjeta para la auditoría. El producto interviene tanto en el entrenamiento como en la auditoría.

Dividimos los clientes con semilla 42 y conservamos la proporción de marcas en cada partición. La ETL comprueba la unicidad de los clientes antes de exportar las variables sin identificadores.

| Partición | Clientes | Uso |
|---|---:|---|
| Entrenamiento | 97.785 | Ajustar los modelos y el preprocesamiento |
| Validación | 32.596 | Elegir el algoritmo con mayor precisión media |
| Prueba | 32.596 | Comparar resultados una vez fijada la elección |

## Comparación de algoritmos

- **Referencia constante.** Asigna a todas las fichas la proporción de marcas del entrenamiento. Permite medir cuánto aporta ordenar los clientes.
- **Regresión logística.** Estima una relación lineal entre las variables y el logaritmo de las probabilidades relativas. Imputamos la mediana, añadimos indicadores de ausencia y estandarizamos con parámetros calculados exclusivamente en entrenamiento.
- **Boosting de árboles por histogramas.** Permite captar interacciones y relaciones no lineales, y admite valores ausentes. Fijamos 120 iteraciones, un máximo de 15 hojas por árbol y una tasa de aprendizaje de 0,07. Desactivamos la parada anticipada.

Con una clase minoritaria del 8,12 %, acertaríamos el 91,88 % de las fichas clasificando a todo el mundo como cero, aunque perderíamos todas las marcas. Por eso elegimos la precisión media (AP), que resume cómo cambia la precisión al recuperar más positivos. El área bajo la curva ROC (AUC) mide la capacidad de ordenar positivos por encima de negativos. Brier mide el error cuadrático medio de las probabilidades. Cuanto menor sea, mejor.

| Modelo | AP validación | AP prueba | AUC prueba | Brier prueba |
|---|---:|---:|---:|---:|
| Constante | 0,0812 | 0,0812 | 0,5000 | 0,07461 |
| Regresión logística | 0,1182 | 0,1232 | 0,6064 | 0,07381 |
| Boosting | **0,1382** | **0,1432** | **0,6378** | **0,07294** |

Elegimos boosting por su AP en validación. En prueba supera a la regresión logística en 0,0200 puntos de AP. La mejora del Brier respecto a la constante es pequeña. Con 300 remuestreos con reemplazo de las fichas de prueba, el intervalo percentil del 95 % para la AP del boosting es de 0,134 a 0,154. Al mantener el modelo fijo, este intervalo deja fuera la variación del entrenamiento y los cambios futuros en la cartera.

## Qué aporta revisar el 10 % de las fichas

Ordenamos las 32.596 fichas de prueba por puntuación descendente y seleccionamos 3.260, redondeando hacia arriba. Resolvemos empates conservando el orden aleatorio de la partición. La referencia constante empata en todas las fichas, por lo que sus 246 aciertos dependen del orden. Una selección al azar tendría unos 265 aciertos en promedio.

| Modelo | Marcas encontradas | Precisión en el cupo | Sensibilidad | Lift |
|---|---:|---:|---:|---:|
| Constante | 246 | 7,55 % | 9,29 % | 0,93 |
| Regresión logística | 479 | 14,69 % | 18,10 % | 1,81 |
| Boosting | 574 | 17,61 % | 21,68 % | 2,17 |

El boosting localiza 95 marcas más que la regresión logística con el mismo esfuerzo. De las 3.260 fichas elegidas, 574 tienen marca (precisión). Esto representa 574 de las 2.647 marcas reales (sensibilidad). El lift de 2,17 indica que la proporción de marcas en el cupo multiplica por 2,17 la tasa de la prueba.

| Selección del boosting | Con marca | Sin marca | Total |
|---|---:|---:|---:|
| Dentro del cupo | 574 | 2.686 | 3.260 |
| Fuera del cupo | 2.073 | 27.263 | 29.336 |

## Interpretación y límites

Al permutar cada variable cinco veces en prueba, la AP cae sobre todo al alterar las denegaciones previas (0,0306), el importe del producto (0,0267) y la cuota (0,0192). Estas caídas indican cuánto depende el modelo de la información de cada variable. Las correlaciones entre variables pueden repartir su importancia. El resultado tampoco demuestra que una denegación cause un incumplimiento.

| Segmento | Fichas de prueba | Marcas reales | Fichas elegidas | Aciertos | Sensibilidad |
|---|---:|---:|---:|---:|---:|
| Producto 1 | 29.457 | 2.487 | 3.255 | 574 | 23,08 % |
| Producto 2 | 3.139 | 160 | 5 | 0 | 0,00 % |

**El cupo global deja fuera las 160 marcas del producto 2.** Solo entran cinco fichas de ese producto. Este resultado corresponde al corte elegido y no permite concluir cómo ordenaría el modelo a los clientes dentro de ese producto. También encontramos diferencias de sensibilidad entre clientes con y sin registros de tarjeta (15,98 % y 24,16 %) y entre las categorías F y M (21,04 % y 22,52 %).

Recomendamos mantener el modelo en evaluación. Primero debemos validar la etiqueta, comprobar la fecha de cada variable y acordar cuánto cuesta revisar una ficha y omitir una marca. Después proponemos comparar el cupo global con cupos por producto en una cohorte posterior, midiendo sensibilidad, precisión y calibración por segmento. Los resultados actuales son insuficientes para automatizar decisiones de crédito.

## Reproducción y evidencias

Desde la raíz del proyecto FinPlus, con las dependencias de `requirements.txt` instaladas, ejecuta `python src/modelo.py`. Si falta `procesado/muestra/*.csv`, ejecuta antes `python src/etl.py` con los datos originales. La ETL del equipo genera la tabla de entrada.

El programa actualiza cuatro archivos agregados en `resultados/`.

- `metricas.csv` compara las tres alternativas en validación y prueba.
- `seleccion.txt` registra el modelo elegido, el tamaño del entrenamiento y el intervalo de AP.
- `importancia.csv` recoge la caída media de AP y su desviación al permutar cada variable.
- `auditoria.csv` desglosa los resultados por género, producto y cobertura. Cada desglose incluye la misma muestra de prueba, por lo que sumar las tres dimensiones contaría cada cliente tres veces.
