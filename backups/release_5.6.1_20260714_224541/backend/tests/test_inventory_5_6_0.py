from app.schemas.repuesto import MovimientoCreate, RepuestoCreate

def test_inventory_defaults():
    item=RepuestoCreate(codigo="BAT-001",nombre="Batería",stock=5,precio=100)
    assert item.stock_minimo == 0
    assert item.unidad == "UN"

def test_adjustment_schema():
    movement=MovimientoCreate(tipo="AJUSTE",cantidad=8,motivo="Inventario físico")
    assert movement.cantidad == 8
