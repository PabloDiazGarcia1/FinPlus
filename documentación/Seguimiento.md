# Seguimiento de FinPlus · Equipo Gris

Organizamos el trabajo en siete hitos. La tabla vincula los criterios del enunciado con los archivos del proyecto. Las referencias a GitHub corresponden a contribuciones observables del repositorio. La planificación por fases recoge el orden de trabajo propuesto y no acredita reuniones ni aprobaciones del comité.

| Fase | Hito y responsable | Evidencia | Criterio de revisión |
|---|---|---|---|
| Inicio | 1. Negocio · Equipo | Memoria técnica, pág. 1 | Distinguir la marca observable de un impago futuro y justificar el 10 % como supuesto. |
| Diseño | 2. Arquitectura · Pablo | Arquitectura.md y [PR 1](https://github.com/PabloDiazGarcia1/FinPlus/pull/1) | Explicar la unión por cliente y los límites del procesamiento local. |
| Preparación | 3. Entorno · Pablo y equipo | README, compose.yml y [PR 5](https://github.com/PabloDiazGarcia1/FinPlus/pull/5) | Reproducir la ejecución en una copia limpia y conservar el panel tras cerrar Docker. |
| Análisis | 4. Datos y EDA · Pablo y Alessandro | [PR 2](https://github.com/PabloDiazGarcia1/FinPlus/pull/2), [PR 7](https://github.com/PabloDiazGarcia1/FinPlus/pull/7), src/eda.py y Exploracion.ipynb | Verificar 162.977 fichas y 46.046 clientes con tarjeta observada. |
| Evaluación | 5. Modelización · Eduardo | [PR 8](https://github.com/PabloDiazGarcia1/FinPlus/pull/8), src/modelo.py y Modelizacion.md | Comparar tres alternativas, elegir por validación y auditar los fallos por producto. |
| Comunicación | 6. Dashboard · Alessandro | [PR 4](https://github.com/PabloDiazGarcia1/FinPlus/pull/4), EDA_KPIs.md y dashboard/Dashboard.html | Comprobar seis KPIs, seis gráficos, cuatro filtros y el retorno a la vista inicial. |
| Cierre | 7. Defensa · Equipo | Memoria_tecnica.pdf y Presentacion_FinPlus.pptx | Revisar las cifras en conjunto, ensayar en menos de diez minutos y comprobar el acceso docente. |

## Resultado de la prueba local

Con los CSV de la convocatoria, Python 3.12, Java 21 y PySpark 3.5.6, src/run_pipeline.py completó las cuatro etapas y src/verificar.py validó los resultados. El modelo elegido obtuvo una AP de 0,1432 en prueba. Encontró 574 marcas en 3.260 fichas y dejó fuera las 160 del producto 2. La prueba local es independiente de la comprobación específica de Docker.

## Coordinación y control de cambios

Usamos ramas de trabajo y solicitudes de integración hacia develop. Antes del cierre, cada responsable revisa su área y otra persona contrasta la salida con la memoria. Debemos verificar el contenedor, el acceso del profesorado y el tiempo de exposición antes de presentar la versión final.
