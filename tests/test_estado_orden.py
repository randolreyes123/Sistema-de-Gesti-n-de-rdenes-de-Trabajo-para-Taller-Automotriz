"""Pruebas automatizadas de las transiciones de órdenes de trabajo."""

import unittest

from src.ordenes.estado import ESTADOS_ORDEN, cambiar_estado


class CambiarEstadoTests(unittest.TestCase):
    def test_flujo_completo_de_una_orden(self):
        estado = ESTADOS_ORDEN[0]
        for siguiente in ESTADOS_ORDEN[1:]:
            estado = cambiar_estado(estado, siguiente)
        self.assertEqual(estado, "Entregado")

    def test_permite_avanzar_de_recepcion_a_diagnostico(self):
        self.assertEqual(cambiar_estado("Recepción", "Diagnóstico"), "Diagnóstico")

    def test_rechaza_saltar_etapas(self):
        with self.assertRaises(ValueError):
            cambiar_estado("Recepción", "En reparación")

    def test_rechaza_retroceder_en_el_flujo(self):
        with self.assertRaises(ValueError):
            cambiar_estado("En reparación", "Diagnóstico")

    def test_rechaza_estado_actual_desconocido(self):
        with self.assertRaises(ValueError):
            cambiar_estado("Pendiente", "Diagnóstico")

    def test_rechaza_nuevo_estado_desconocido(self):
        with self.assertRaises(ValueError):
            cambiar_estado("Recepción", "Cancelada")

    def test_entregado_es_un_estado_terminal(self):
        with self.assertRaises(ValueError):
            cambiar_estado("Entregado", "Recepción")

    def test_rechaza_repetir_el_mismo_estado(self):
        with self.assertRaises(ValueError):
            cambiar_estado("Diagnóstico", "Diagnóstico")


if __name__ == "__main__":
    unittest.main()
