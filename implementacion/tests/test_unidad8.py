"""Regresión de la Unidad VIII: la optimización conserva el historial."""
import unittest
from orden_estado import Estado, OrdenTrabajo, TransicionInvalida


class PruebasHistorialOptimizado(unittest.TestCase):
    def test_historial_conserva_los_cinco_textos(self):
        orden = OrdenTrabajo("OT-001", "CL-01", "VH-01", diagnostico="Frenos",
                             aprobada=True, reparacion_registrada=True)
        for _ in range(5):
            orden.avanzar()
        self.assertEqual(orden.historial, [
            "Recepción -> Diagnóstico",
            "Diagnóstico -> Esperando aprobación",
            "Esperando aprobación -> En reparación",
            "En reparación -> Terminado",
            "Terminado -> Entregado",
        ])

    def test_error_no_altera_estado_ni_historial(self):
        orden = OrdenTrabajo("", "CL-01", "VH-01")
        with self.assertRaises(TransicionInvalida):
            orden.avanzar()
        self.assertEqual(orden.estado, Estado.RECEPCION)
        self.assertEqual(orden.historial, [])


if __name__ == "__main__":
    unittest.main()
