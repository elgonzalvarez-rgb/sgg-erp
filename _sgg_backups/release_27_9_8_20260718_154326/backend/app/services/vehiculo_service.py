import calendar
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.core.exceptions import ConflictException, NotFoundException
from app.models.cliente import Cliente
from app.models.vehiculo import Vehiculo
from app.schemas.vehiculo import VehiculoCreate, VehiculoUpdate
class VehiculoService:
    def __init__(self,db:Session): self.db=db
    def listar(self):
        statement = (
            select(Vehiculo)
            .options(selectinload(Vehiculo.cliente))
            .order_by(Vehiculo.patente)
        )
        return list(self.db.scalars(statement).all())
    def obtener(self,id:int):
        obj=self.db.get(Vehiculo,id)
        if not obj: raise NotFoundException('Vehículo',id)
        return obj
    def crear(self,data:VehiculoCreate):
        if not self.db.get(Cliente,data.cliente_id): raise NotFoundException('Cliente',data.cliente_id)
        if self.db.scalar(select(Vehiculo).where(Vehiculo.patente==data.patente)): raise ConflictException('Ya existe un vehículo con esa patente.')
        if data.vin and self.db.scalar(select(Vehiculo).where(Vehiculo.vin==data.vin)): raise ConflictException('Ya existe un vehículo con ese VIN.')
        values=data.model_dump()
        if data.tipo_vehiculo=='CENTRAL_HIDRAULICA':
            base=data.fecha_ultima_visita or data.fecha_instalacion
            values['frecuencia_meses']=6
            values['proxima_visita']=self._add_months(base,6) if base else None
            values['kilometraje']=0
        obj=Vehiculo(**values); self.db.add(obj); self.db.commit(); self.db.refresh(obj); return obj
    def actualizar(self,id:int,data:VehiculoUpdate):
        obj=self.obtener(id)
        changes=data.model_dump(exclude_unset=True)
        if 'cliente_id' in changes and not self.db.get(Cliente,changes['cliente_id']):
            raise NotFoundException('Cliente',changes['cliente_id'])
        if 'patente' in changes and self.db.scalar(select(Vehiculo).where(Vehiculo.patente==changes['patente'],Vehiculo.id!=id)):
            raise ConflictException('Ya existe un vehículo con esa patente.')
        if changes.get('vin') and self.db.scalar(select(Vehiculo).where(Vehiculo.vin==changes['vin'],Vehiculo.id!=id)):
            raise ConflictException('Ya existe un vehículo con ese VIN.')
        resulting_type=changes.get('tipo_vehiculo',obj.tipo_vehiculo)
        if resulting_type=='CENTRAL_HIDRAULICA':
            base=changes.get('fecha_ultima_visita',obj.fecha_ultima_visita) or changes.get('fecha_instalacion',obj.fecha_instalacion)
            changes['frecuencia_meses']=6
            changes['proxima_visita']=self._add_months(base,6) if base else None
            changes['kilometraje']=0
        for k,v in changes.items(): setattr(obj,k,v)
        self.db.commit(); self.db.refresh(obj); return obj
    def eliminar(self,id:int): obj=self.obtener(id); obj.activo=False; self.db.commit(); return {'success':True}
    def obtener_por_patente(self,patente:str): return self.db.scalar(select(Vehiculo).where(Vehiculo.patente==patente.replace('-','').replace(' ','').upper()))
    def obtener_por_cliente(self,cliente_id:int): return list(self.db.scalars(select(Vehiculo).where(Vehiculo.cliente_id==cliente_id)).all())
    @staticmethod
    def _add_months(value:date,months:int):
        month=value.month-1+months
        year=value.year+month//12
        month=month%12+1
        day=min(value.day,calendar.monthrange(year,month)[1])
        return date(year,month,day)
