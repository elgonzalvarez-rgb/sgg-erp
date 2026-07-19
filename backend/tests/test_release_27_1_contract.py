"""Contratos mínimos que deben mantenerse durante la estabilización 27.1."""

from main import app


def test_openapi_exposes_pilot_routes():
    paths = app.openapi()["paths"]

    expected_prefixes = (
        "/auth",
        "/clientes",
        "/vehiculos",
        "/receptions",
        "/work-orders",
        "/quotes",
    )

    for prefix in expected_prefixes:
        assert any(path.startswith(prefix) for path in paths), prefix


def test_system_routes_are_unique():
    paths = app.openapi()["paths"]

    assert "/" in paths
    assert "/health" in paths
    assert len(paths) == len(set(paths))
