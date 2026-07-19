from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.exceptions import ConflictException, NotFoundException
from app.models.cliente import Cliente
from app.models.vehiculo import Vehiculo
from app.schemas.vehiculo import VehiculoCreate, VehiculoUpdate
class VehiculoService:
    def __init__(self,db:Session): self.db=db
    def listar(self): return list(self.db.scalars(select(Vehiculo).order_by(Vehiculo.patente)).all())
    def obtener(self,id:int):
        obj=self.db.get(Vehiculo,id)
        if not obj: raise NotFoundException('Vehículo',id)
        return obj
    def crear(self,data:VehiculoCreate):
        if not self.db.get(Cliente,data.cliente_id): raise NotFoundException('Cliente',data.cliente_id)
        if self.db.scalar(select(Vehiculo).where(Vehiculo.patente==data.patente)): raise ConflictException('Ya existe un vehículo con esa patente.')
        if data.vin and self.db.scalar(select(Vehiculo).where(Vehiculo.vin==data.vin)): raise ConflictException('Ya existe un vehículo con ese VIN.')
        obj=Vehiculo(**data.model_dump()); self.db.add(obj); self.db.commit(); self.db.refresh(obj); return obj
    def actualizar(self,id:int,data:VehiculoUpdate):
        obj=self.obtener(id)
        changes=data.model_dump(exclude_unset=True)
        if 'cliente_id' in changes and not self.db.get(Cliente,changes['cliente_id']):
            raise NotFoundException('Cliente',changes['cliente_id'])
        if 'patente' in changes and self.db.scalar(select(Vehiculo).where(Vehiculo.patente==changes['patente'],Vehiculo.id!=id)):
            raise ConflictException('Ya existe un vehículo con esa patente.')
        if changes.get('vin') and self.db.scalar(select(Vehiculo).where(Vehiculo.vin==changes['vin'],Vehiculo.id!=id)):
            raise ConflictException('Ya existe un vehículo con ese VIN.')
        for k,v in changes.items(): setattr(obj,k,v)
        self.db.commit(); self.db.refresh(obj); return obj
    def eliminar(self,id:int): obj=self.obtener(id); obj.activo=False; self.db.commit(); return {'success':True}
    def obtener_por_patente(self,patente:str): return self.db.scalar(select(Vehiculo).where(Vehiculo.patente==patente.replace('-','').replace(' ','').upper()))
    def obtener_por_cliente(self,cliente_id:int): return list(self.db.scalars(select(Vehiculo).where(Vehiculo.cliente_id==cliente_id)).all())
