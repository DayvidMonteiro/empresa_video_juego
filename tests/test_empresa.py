import pytest
from unittest.mock import MagicMock
from services.empresa import EmpresaVideojuegos


def make_empresa(consultar_side_effect=None, consultar_return=None):
    db = MagicMock()
    if consultar_side_effect:
        db.consultar.side_effect = consultar_side_effect
    elif consultar_return is not None:
        db.consultar.return_value = consultar_return
    return EmpresaVideojuegos(db)


class TestComprarJuego:
    def test_compra_duplicada_lanza_error(self):
        db = MagicMock()
        # jugador con saldo, juego con precio, y compra previa existente
        db.consultar.side_effect = [
            [(100,)],   # saldo del jugador
            [(20,)],    # precio del juego
            [(1,)],     # compra duplicada encontrada
        ]
        empresa = EmpresaVideojuegos(db)

        with pytest.raises(ValueError, match="Ya tienes este juego en tu biblioteca"):
            empresa.comprar_juego(id_jugador=1, id_juego=5)

        db.ejecutar.assert_not_called()

    def test_compra_nueva_no_lanza_error(self):
        db = MagicMock()
        db.consultar.side_effect = [
            [(100,)],   # saldo del jugador
            [(20,)],    # precio del juego
            [],         # sin compra previa
        ]
        empresa = EmpresaVideojuegos(db)

        resultado = empresa.comprar_juego(id_jugador=1, id_juego=5)

        assert resultado is True
        assert db.ejecutar.call_count == 2  # INSERT compra + UPDATE saldo
