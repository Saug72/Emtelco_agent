from pytest import fixture
import mock_data


CLIENTES_ORIGINAL = {
    k: dict(v) for k, v in mock_data.CLIENTES.items()
}
CATALOGO_ORIGINAL = list(mock_data.CATALOGO)
PEDIDOS_ORIGINAL = {
    k: dict(v) for k, v in mock_data.PEDIDOS.items()
}
GARANTIAS_ORIGINAL = {
    k: dict(v) for k, v in mock_data.GARANTIAS.items()
}


@fixture(autouse=True)
def reset_mock_data():
    mock_data.CLIENTES.clear()
    mock_data.CLIENTES.update(
        {k: dict(v) for k, v in CLIENTES_ORIGINAL.items()}
    )
    mock_data.CATALOGO[:] = CATALOGO_ORIGINAL
    mock_data.PEDIDOS.clear()
    mock_data.PEDIDOS.update(
        {k: dict(v) for k, v in PEDIDOS_ORIGINAL.items()}
    )
    mock_data.GARANTIAS.clear()
    mock_data.GARANTIAS.update(
        {k: dict(v) for k, v in GARANTIAS_ORIGINAL.items()}
    )
