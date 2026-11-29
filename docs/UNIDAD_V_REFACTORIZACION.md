# Unidad V — Mantenimiento y refactorización RF-03 / HU-02

## Hallazgo y estrategia
Las no conformidades NC-01 y NC-02 de la Unidad III se relacionaron con validaciones de texto. Tras corregirlas, quedaron dos implementaciones de la misma regla en Recepcion y Diagnostico. Se aplica mantenimiento perfectivo/preventivo mediante extracción de función, sin modificar requisitos ni el patrón State.

## Cambio
Antes: Recepcion usaba isinstance(v, str) and v.strip(); Diagnostico usaba not isinstance(...) or not ...strip().
Después: ambos reutilizan _texto_no_vacio(valor), que devuelve isinstance(valor, str) and bool(valor.strip()). Se conservan mensajes, estados e historial.
Implementaciones de la regla: 2 -> 1; sitios consumidores: 2 -> 2.

Commit de código: [6dc4878](https://github.com/randolreyes123/Sistema-de-Gesti-n-de-rdenes-de-Trabajo-para-Taller-Automotriz/commit/6dc4878d4b23fb46c640f24f2ca1e0e1f86ff591).

## Validación
Ejecutada en entorno Linux, Python 3.13.5, sobre copias locales de los tres archivos verificadas mediante git hash-object contra los blobs del repositorio.
Resultado: 14 pruebas ejecutadas, 14 aprobadas, 0 fallos, 0 errores; tiempo registrado 0.001 s (no es benchmark).
Se conservaron los dos archivos de pruebas de Unidad III sin cambios.

```text
Ran 14 tests in 0.001s
OK
```

Reproducción en PowerShell desde la raíz:
```powershell
$env:PYTHONPATH = (Resolve-Path ./implementacion).Path
python -m unittest discover -s implementacion/tests -v
```

Alcance: lógica de negocio aislada; no valida API, interfaz ni persistencia. La mejora reduce duplicación y riesgo de divergencia; no demuestra mejoras de rendimiento.
