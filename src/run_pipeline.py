"""Ejecuta de forma secuencial las fases del proyecto FinPlus."""

import os
import subprocess
import sys
from pathlib import Path

# Definir la carpeta principal del proyecto
ROOT = Path(__file__).resolve().parent.parent
ENV = os.environ.copy()
ENV.update({
    "OMP_NUM_THREADS": "2",
    "OPENBLAS_NUM_THREADS": "1",
    "SPARK_LOCAL_IP": "127.0.0.1",
})

# Ejecutar las fases en el mismo orden que se explica en el README
STEPS = [
    "src/etl.py",
    "src/eda.py",
    "src/modelo.py",
    "src/verificar.py",
]

for step in STEPS:
    print(f"\n--- Ejecutando {step} ---", flush=True)
    subprocess.run([sys.executable, step], cwd=ROOT, env=ENV, check=True)

print("\nPipeline FinPlus completado correctamente.", flush=True)
