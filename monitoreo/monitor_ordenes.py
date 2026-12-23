"""Monitoreo bajo carga del ciclo de vida de las órdenes de trabajo (RF-03).

Mide OrdenTrabajo.avanzar() con 100, 1,000 y 10,000 órdenes. Cada orden recorre
las cinco transiciones, de Recepción a Entregado. Solo usa la biblioteca estándar.

Uso, desde la raíz del repositorio:
    python monitoreo/monitor_ordenes.py --etiqueta antes
    python monitoreo/monitor_ordenes.py --etiqueta despues
    python monitoreo/monitor_ordenes.py --comparar
"""
import argparse
import cProfile
import gc
import json
import platform
import pstats
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "implementacion"))
from orden_estado import Estado, OrdenTrabajo, TransicionInvalida  # noqa: E402

CARGAS = (100, 1_000, 10_000)
REPETICIONES = 30
TRANSICIONES = 5
RESULTADOS = Path(__file__).resolve().parent / "resultados"


def crear_ordenes(cantidad):
    return [
        OrdenTrabajo(f"OT-{i}", f"C-{i}", f"V-{i}", diagnostico="Cambio de frenos",
                     aprobada=True, reparacion_registrada=True)
        for i in range(cantidad)
    ]


def procesar(ordenes):
    """Lleva cada orden hasta Entregado y devuelve la cantidad de errores."""
    errores = 0
    for orden in ordenes:
        try:
            for _ in range(TRANSICIONES):
                orden.avanzar()
        except TransicionInvalida:
            errores += 1
    return errores


def medir(cantidad):
    tiempos, errores, completadas = [], 0, 0
    for _ in range(REPETICIONES):
        ordenes = crear_ordenes(cantidad)
        gc.collect()
        inicio = time.perf_counter()
        errores += procesar(ordenes)
        tiempos.append((time.perf_counter() - inicio) * 1000)
        completadas += sum(o.estado is Estado.ENTREGADO for o in ordenes)

    # La memoria se mide aparte: tracemalloc altera los tiempos.
    ordenes = crear_ordenes(cantidad)
    gc.collect()
    tracemalloc.start()
    procesar(ordenes)
    memoria = tracemalloc.get_traced_memory()[0] / 1024
    tracemalloc.stop()

    mediana = statistics.median(tiempos)
    return {
        "ordenes": cantidad,
        "mediana_ms": round(mediana, 3),
        "minimo_ms": round(min(tiempos), 3),
        "maximo_ms": round(max(tiempos), 3),
        "us_por_transicion": round(mediana * 1000 / (cantidad * TRANSICIONES), 3),
        "memoria_kib": round(memoria, 1),
        "errores": errores,
        "completadas": completadas,
        "esperadas": cantidad * REPETICIONES,
    }


def monitorear(etiqueta):
    RESULTADOS.mkdir(exist_ok=True)
    procesar(crear_ordenes(1_000))  # calentamiento
    datos = {
        "etiqueta": etiqueta,
        "python": platform.python_version(),
        "sistema": platform.system(),
        "repeticiones": REPETICIONES,
        "mediciones": [medir(n) for n in CARGAS],
    }
    (RESULTADOS / f"{etiqueta}.json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"MONITOREO: {etiqueta} | Python {datos['python']} | "
          f"{datos['sistema']} | {REPETICIONES} repeticiones")
    print(f"{'Órdenes':>8} {'Mediana ms':>11} {'Mín ms':>9} {'Máx ms':>9} "
          f"{'us/trans.':>10} {'Memoria KiB':>12} {'Errores':>8}")
    for m in datos["mediciones"]:
        print(f"{m['ordenes']:>8} {m['mediana_ms']:>11.3f} {m['minimo_ms']:>9.3f} "
              f"{m['maximo_ms']:>9.3f} {m['us_por_transicion']:>10.3f} "
              f"{m['memoria_kib']:>12.1f} {m['errores']:>8}")

    ordenes = crear_ordenes(10_000)
    perfil = cProfile.Profile()
    perfil.runcall(procesar, ordenes)
    print("\nPERFIL cProfile (10,000 órdenes, ordenado por tiempo propio)")
    pstats.Stats(perfil).strip_dirs().sort_stats("tottime").print_stats(10)


def comparar():
    antes, despues = (
        json.loads((RESULTADOS / f"{e}.json").read_text(encoding="utf-8"))
        for e in ("antes", "despues"))
    print("COMPARACIÓN ANTES / DESPUÉS")
    print(f"{'Órdenes':>8} {'Antes ms':>10} {'Después ms':>11} {'Reducción':>10} "
          f"{'Antes KiB':>11} {'Después KiB':>12} {'Reducción':>10}")
    for a, d in zip(antes["mediciones"], despues["mediciones"]):
        t = (1 - d["mediana_ms"] / a["mediana_ms"]) * 100
        k = (1 - d["memoria_kib"] / a["memoria_kib"]) * 100
        print(f"{a['ordenes']:>8} {a['mediana_ms']:>10.3f} {d['mediana_ms']:>11.3f} "
              f"{t:>9.1f}% {a['memoria_kib']:>11.1f} {d['memoria_kib']:>12.1f} {k:>9.1f}%")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--etiqueta", choices=("antes", "despues"), default="antes")
    p.add_argument("--comparar", action="store_true")
    a = p.parse_args()
    comparar() if a.comparar else monitorear(a.etiqueta)
