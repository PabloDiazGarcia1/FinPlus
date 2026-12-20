# FinPlus · Equipo Gris

Fundamentos de Big Data · Ciencia de Datos · Universidad Europea · 2026–2027

Estudiamos si una revisión del 10 % de la cartera puede concentrar más casos marcados. En la prueba localizamos 574 marcas entre 3.260 fichas, frente a unas 265 esperadas al azar. Las 160 marcas del producto 2 quedan fuera. Recomendamos validar el modelo por producto antes de cualquier uso operativo.

## Entregables

- [Memoria técnica](documentación/Memoria_tecnica.pdf) y [presentación](documentación/Presentacion_FinPlus.pdf) con [versión editable](documentación/Presentacion_FinPlus.pptx).
- [Dashboard](dashboard/Dashboard.html). Descarga el HTML y ábrelo en un navegador. Funciona sin conexión con los agregados incorporados.
- [Arquitectura](documentación/Arquitectura.md), [análisis y KPIs](documentación/EDA_KPIs.md), [modelización](documentación/Modelizacion.md) y [seguimiento](documentación/Seguimiento.md).
- [Notebook de resultados](Exploracion.ipynb). Las salidas guardadas permiten revisar los cálculos antes de ejecutar.

| Integrante | Responsabilidad |
|---|---|
| Pablo Díaz | Ingeniería de datos, PySpark, controles e infraestructura |
| Alessandro Matos | Exploración, indicadores y dashboard |
| Eduardo Caicedo | Modelización, evaluación y auditoría por segmentos |

## Ejecución en Windows con PowerShell

Usamos Docker Desktop con contenedores Linux. Python, Java y PySpark se instalan dentro de la imagen. Puedes ejecutar todo desde PowerShell sin configurar un entorno virtual en Windows.

### 1. Abrir la carpeta correcta

Instala [Docker Desktop para Windows](https://docs.docker.com/desktop/setup/install/windows-install/) y ábrelo. Si eliges el motor WSL 2, completa la configuración que indica el instalador. Espera a que arranque el motor.

Si ya tienes el repositorio, abre en VS Code la carpeta FinPlus que contiene compose.yml, Dockerfile y src. Selecciona Terminal → Nueva terminal → PowerShell. Para una copia nueva de la rama de trabajo del equipo, usa Git para Windows desde una carpeta que aún no contenga FinPlus.

```powershell
git clone --branch develop https://github.com/PabloDiazGarcia1/FinPlus.git
Set-Location .\FinPlus
```

Comprueba que tienes el proyecto y Docker disponibles. Ejecuta los bloques en la misma terminal.

```powershell
Get-Location
Get-Item .\compose.yml, .\Dockerfile, .\src\run_pipeline.py
docker version
docker compose version
docker info --format '{{.OSType}}'
```

La última orden debe mostrar `linux`. Si falta alguno de los archivos o el motor no responde, consulta la [guía de Docker para Windows](documentación/Documencion_tecnica_docker.md).

### 2. Colocar los dos CSV de la asignatura

```powershell
New-Item -ItemType Directory -Force -Path .\datos | Out-Null
Invoke-Item .\datos
```

Copia con el Explorador de archivos CLIENTS.csv y BEHAVIOURAL.csv en la carpeta que se acaba de abrir. Conserva los nombres originales, sin sufijos de descarga como (1). Comprueba que existen y que su tamaño es mayor que cero.

```powershell
Get-Item .\datos\CLIENTS.csv, .\datos\BEHAVIOURAL.csv | Select-Object Name, Length
```

El diccionario Excel sirve para interpretar las variables. El programa solo lee los dos CSV. Los datos de entrada y las tablas individuales deben permanecer fuera de Git.

### 3. Ejecutar el proceso

La primera construcción requiere conexión a Internet. El programa vuelve a generar los archivos de procesado, resultados y el dashboard. Conserva aparte cualquier salida anterior que necesites.

```powershell
docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw "Revisa compose.yml antes de continuar" }
$inicio = Get-Date
docker compose up --build --abort-on-container-exit --exit-code-from finplus
$codigo = $LASTEXITCODE
if ($codigo -ne 0) { throw "Error de ejecución. Consulta docker compose logs finplus" }
```

Espera a ver «Verificación completada correctamente» y «Pipeline FinPlus completado correctamente». El servicio termina tras procesar los datos. Si falla, revisa los registros antes de retirar el contenedor.

### 4. Revisar resultados y abrir el panel

```powershell
Get-Content .\resultados\seleccion.txt -Encoding UTF8
$metricas = Import-Csv .\resultados\metricas.csv -Encoding UTF8
$metricas.Count
$metricas | Where-Object { $_.particion -eq 'prueba' } | Format-Table modelo, AP, AUC, cupo, aciertos
Get-Item .\dashboard\Dashboard.html | Select-Object FullName, LastWriteTime
Invoke-Item .\dashboard\Dashboard.html
docker compose down
```

Con los CSV de la convocatoria esperamos seis filas de métricas, tres de ellas de prueba. Boosting obtiene 574 aciertos en 3.260 fichas. El panel debe mostrar 162.977 clientes y 13.236 marcas. Selecciona Producto 2 y comprueba que aparecen 15.507 clientes y un 4,75 % con registros de tarjeta. Restablece los filtros al terminar.

El panel también se puede abrir directamente con doble clic para consultar los resultados guardados. La fecha de modificación permite comprobar si se regeneró durante la ejecución. El notebook conserva salidas para consultarlas sin repetir el proceso.

Consulta la [guía técnica](documentación/Documencion_tecnica_docker.md) para repetir únicamente la modelización, verificar los datos o resolver errores en Windows.