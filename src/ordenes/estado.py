"""Reglas de transición para las órdenes de trabajo del taller."""

ESTADOS_ORDEN = (
    "Recepción",
    "Diagnóstico",
    "Esperando aprobación",
    "En reparación",
    "Terminado",
    "Entregado",
)

_TRANSICIONES_PERMITIDAS = {
    "Recepción": {"Diagnóstico"},
    "Diagnóstico": {"Esperando aprobación"},
    "Esperando aprobación": {"En reparación"},
    "En reparación": {"Terminado"},
    "Terminado": {"Entregado"},
    "Entregado": set(),
}


def cambiar_estado(estado_actual: str, nuevo_estado: str) -> str:
    """Valida y devuelve el nuevo estado de una orden de trabajo.

    Raises:
        ValueError: si alguno de los estados no existe o la transición
            no está permitida por el flujo definido para el taller.
    """
    if estado_actual not in _TRANSICIONES_PERMITIDAS:
        raise ValueError(f"Estado actual no válido: {estado_actual!r}")

    if nuevo_estado not in ESTADOS_ORDEN:
        raise ValueError(f"Nuevo estado no válido: {nuevo_estado!r}")

    if nuevo_estado not in _TRANSICIONES_PERMITIDAS[estado_actual]:
        raise ValueError(
            f"Transición no permitida: {estado_actual!r} -> {nuevo_estado!r}"
        )

    return nuevo_estado
