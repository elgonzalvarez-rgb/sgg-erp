from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.exceptions import ConflictException, NotFoundException
from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteUpdate
class ClienteService:
    def __init__(self,db:Session): self.db=db
    def listar(self): return list(self.db.scalars(select(Cliente).order_by(Cliente.nombre)).all())
    def obtener(self,id:int):
        obj=self.db.get(Cliente,id)
        if not obj: raise NotFoundException('Cliente',id)
        return obj
    def crear(self,data:ClienteCreate):
        rut=data.rut.strip().upper()
        if self.db.scalar(select(Cliente).where(Cliente.rut==rut)): raise ConflictException('Ya existe un cliente con ese RUT.')
        obj=Cliente(**data.model_dump(),rut=rut); self.db.add(obj); self.db.commit(); self.db.refresh(obj); return obj
    def actualizar(self,id:int,data:ClienteUpdate):
        obj=self.obtener(id); values=data.model_dump(exclude_unset=True)
        if 'rut' in values and values['rut']: values['rut']=values['rut'].strip().upper()
        for k,v in values.items(): setattr(obj,k,v)
        self.db.commit(); self.db.refresh(obj); return obj
    def eliminar(self,id:int): obj=self.obtener(id); obj.activo=False; self.db.commit(); return {'success':True}
