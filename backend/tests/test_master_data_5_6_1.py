from app.schemas.cliente import ClienteCreate
from app.schemas.repuesto import RepuestoCreate
def test_client_master_fields():
    c=ClienteCreate(rut='76.123.456-7',nombre='Empresa',region='Metropolitana',condicion_pago='30 días')
    assert c.activo is True
def test_part_master_fields():
    p=RepuestoCreate(codigo='REP-1',nombre='Filtro',categoria='Filtros',costo=100,precio=150)
    assert p.precio==150
