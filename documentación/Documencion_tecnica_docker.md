# Ejecución de FinPlus con Docker

Usamos un único servicio de ejecución por lotes. La imagen instala Java 21 y libgomp1 sobre Python 3.12 en Debian Trixie. Las versiones de PySpark, NumPy, pandas, SciPy y scikit-learn proceden de requirements.txt. La imagen incluye el código y la plantilla HTML. Los archivos de clientes se leen desde el equipo anfitrión.

| Carpeta local | Ruta del contenedor | Uso |
|---|---|---|
| datos | /app/datos | Solo lectura de CLIENTS.csv y BEHAVIOURAL.csv |
| procesado | /app/procesado | Parquet y exportación intermedia |
| resultados | /app/resultados | Agregados CSV, JSON y TXT |
| dashboard | /app/dashboard | HTML generado en cada ejecución |

## Cómo interpretar las rutas en Windows

Desde la carpeta del proyecto en PowerShell, `.\datos` corresponde a la carpeta del equipo que el contenedor lee como `/app/datos`. Las rutas de la segunda columna pertenecen al entorno Linux de Docker Desktop. No hay que crear una carpeta C:\app ni cambiar las barras del Dockerfile o de compose.yml. Las rutas relativas permiten usar el proyecto aunque el nombre de usuario o la unidad de Windows cambien.

## Ejecución inicial

Sigue primero los pasos del [README](../README.md) con Docker Desktop abierto y el motor de contenedores Linux activo. Comprueba el motor con `docker info --format '{{.OSType}}'`. Si utilizas WSL 2, consulta su estado con `wsl --status`. La instalación y los requisitos de Windows se detallan en la [guía de Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/).

Desde PowerShell, comprueba los dos archivos y la configuración antes de ejecutar.

```powershell
Get-Item .\datos\CLIENTS.csv, .\datos\BEHAVIOURAL.csv
docker compose config
docker compose up --build --abort-on-container-exit --exit-code-from finplus
$codigo = $LASTEXITCODE
Write-Output "Código de salida del servicio: $codigo"
```

Un código 0 junto con el mensaje final acredita que el proceso terminó. Si falla, ejecuta `docker compose logs --tail 100 finplus` antes de usar `docker compose down`. La referencia de [Docker Compose](https://docs.docker.com/reference/cli/docker/compose/up/) explica cómo se recoge el código de salida del servicio.

## Qué ejecuta cada integrante

El programa src/run_pipeline.py ejecuta las cuatro etapas en el orden de la tabla. Para repetir una parte concreta, usa la siguiente orden de PowerShell desde la raíz, después de construir la imagen. Si cambias el código, ejecuta primero `docker compose build finplus`.

| Etapa | Comando independiente | Requisito |
|---|---|---|
| ETL de Pablo | `docker compose run --rm finplus python src/etl.py` | CSV originales en datos |
| EDA y panel de Alessandro | `docker compose run --rm finplus python src/eda.py` | Exportación en procesado/muestra |
| Modelos de Eduardo | `docker compose run --rm finplus python src/modelo.py` | Exportación en procesado/muestra |
| Comprobaciones del equipo | `docker compose run --rm finplus python src/verificar.py` | Salidas de las tres etapas anteriores |


```powershell
docker compose run --rm finplus python src/verificar.py
if ($LASTEXITCODE -ne 0) { throw "Revisa las salidas antes de continuar" }
Get-ChildItem .\resultados
Get-Content .\resultados\seleccion.txt -Encoding UTF8
Invoke-Item .\dashboard\Dashboard.html
docker compose down
```