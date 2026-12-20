# Documentación técnica – Configuración Docker de FinPlus

## 1. Objetivo

El objetivo de esta configuración es facilitar la ejecución del proyecto FinPlus en un entorno controlado, evitando tener que instalar manualmente todas las dependencias de Python en cada equipo.

Para ello se utiliza Docker, que permite preparar el entorno de ejecución, y Docker Compose, que facilita la construcción y el arranque del contenedor.

## 2. Archivos de configuración

La configuración está formada por cuatro archivos:

- **Dockerfile:** define cómo se construye la imagen del proyecto. Prepara el entorno de Python, instala las dependencias y copia los archivos necesarios.
- **requirements.txt:** recoge las librerías que necesita el proyecto y sus versiones.
- **.dockerignore:** indica qué archivos y carpetas no es necesario incluir al construir la imagen.
- **compose.yml:** define cómo se inicia el contenedor y qué carpetas del proyecto se conectan con él.

## 3. Dependencias

El archivo `requirements.txt` incluye las siguientes librerías:

- PySpark 3.5.6
- NumPy 2.3.5
- SciPy 1.17.0
- Pandas 2.2.3
- Scikit-learn 1.8.0

De esta forma, se intenta mantener el mismo entorno de trabajo entre los distintos equipos.

## 4. Funcionamiento de Docker Compose

El archivo `compose.yml` permite construir la imagen a partir del Dockerfile y arrancar el contenedor con una configuración común.

Además, conecta las carpetas locales con las carpetas correspondientes dentro del contenedor:

- `datos`: contiene los datos de entrada.
- `procesado`: almacena los datos procesados.
- `resultados`: recoge los archivos generados durante la ejecución.

Estas conexiones permiten conservar los archivos generados en el equipo, incluso después de detener o eliminar el contenedor.

## 5. Ejecución del proyecto

Para iniciar el proyecto hay que abrir una terminal en la carpeta principal de FinPlus y ejecutar:

```bash
docker compose up --build
```

Este comando construye la imagen si es necesario y arranca el contenedor.

El Dockerfile tiene configurado como comando de inicio:

```dockerfile
CMD ["python", "src/run_pipeline.py"]
```


Para detener el contenedor se utiliza:

```bash
docker compose down
```

## 6. Estructura de los archivos

Los archivos principales de configuración quedan organizados de la siguiente manera:

```text
FinPlus/
├── src/
│   └── run_pipeline.py
├── datos/
├── procesado/
├── resultados/
├── .dockerignore
├── Dockerfile
├── requirements.txt
└── compose.yml
```
