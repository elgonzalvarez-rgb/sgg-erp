from fastapi import APIRouter,Depends,status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.cliente import ClienteCreate,ClienteRead,ClienteUpdate
from app.services.cliente_service import ClienteService
router=APIRouter(prefix='/clientes',tags=['Clientes'])
@router.get('/',response_model=list[ClienteRead])
def listar(db:Session=Depends(get_db)): return ClienteService(db).listar()
@router.get('/{cliente_id}',response_model=ClienteRead)
def obtener(cliente_id:int,db:Session=Depends(get_db)): return ClienteService(db).obtener(cliente_id)
@router.post('/',response_model=ClienteRead,status_code=status.HTTP_201_CREATED)
def crear(data:ClienteCreate,db:Session=Depends(get_db)): return ClienteService(db).crear(data)
@router.put('/{cliente_id}',response_model=ClienteRead)
def actualizar(cliente_id:int,data:ClienteUpdate,db:Session=Depends(get_db)): return ClienteService(db).actualizar(cliente_id,data)
@router.delete('/{cliente_id}')
def eliminar(cliente_id:int,db:Session=Depends(get_db)): return ClienteService(db).eliminar(cliente_id)
