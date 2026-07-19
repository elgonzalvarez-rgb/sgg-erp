from __future__ import annotations
from io import BytesIO
from openpyxl import load_workbook
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.cliente import Cliente
from app.models.vehiculo import Vehiculo
from app.models.repuesto import Repuesto

TRUE_VALUES={'SI','SÍ','TRUE','1','YES'}
def text(v): return str(v).strip() if v is not None else ''
def boolean(v,default=True): return default if v in (None,'') else text(v).upper() in TRUE_VALUES

def rows(ws):
    headers=[text(c.value) for c in ws[1]]
    for index,values in enumerate(ws.iter_rows(min_row=2,values_only=True),start=2):
        if not any(v not in (None,'') for v in values): continue
        yield index,{headers[i]:values[i] if i<len(values) else None for i in range(len(headers))}

class MasterDataImportService:
    def __init__(self,db:Session): self.db=db
    def process(self,content:bytes,mode:str='OMITIR',dry_run:bool=True):
        wb=load_workbook(BytesIO(content),data_only=True,read_only=True)
        result={'dry_run':dry_run,'mode':mode,'clientes':self._summary(),'vehiculos':self._summary(),'repuestos':self._summary(),'issues':[]}
        if 'CLIENTES' in wb.sheetnames: self._clients(wb['CLIENTES'],mode,dry_run,result)
        if 'VEHICULOS' in wb.sheetnames: self._vehicles(wb['VEHICULOS'],mode,dry_run,result)
        if 'REPUESTOS' in wb.sheetnames: self._parts(wb['REPUESTOS'],mode,dry_run,result)
        if not dry_run: self.db.commit()
        else: self.db.rollback()
        return result
    @staticmethod
    def _summary(): return {'processed':0,'valid':0,'created':0,'updated':0,'skipped':0,'rejected':0}
    def _issue(self,result,sheet,row,field,message): result['issues'].append({'sheet':sheet,'row':row,'field':field,'message':message}); result[sheet.lower()]['rejected']+=1
    def _clients(self,ws,mode,dry,result):
        s=result['clientes']
        for row,d in rows(ws):
            s['processed']+=1; rut=text(d.get('rut')).upper(); name=text(d.get('nombre'))
            if not rut or not name: self._issue(result,'CLIENTES',row,None,'RUT y nombre son obligatorios.'); continue
            obj=self.db.scalar(select(Cliente).where(Cliente.rut==rut)); values={'rut':rut,'nombre':name,'giro':text(d.get('giro')) or None,'contacto':text(d.get('contacto')) or None,'telefono':text(d.get('telefono')) or None,'email':text(d.get('email')) or None,'direccion':text(d.get('direccion')) or None,'comuna':text(d.get('comuna')) or None,'ciudad':text(d.get('ciudad')) or None,'region':text(d.get('region')) or None,'condicion_pago':text(d.get('condicion_pago')) or None,'observaciones':text(d.get('observaciones')) or None,'activo':boolean(d.get('activo'))}
            s['valid']+=1
            if obj:
                if mode=='ACTUALIZAR':
                    for k,v in values.items(): setattr(obj,k,v)
                    s['updated']+=1
                else: s['skipped']+=1
            else: self.db.add(Cliente(**values)); s['created']+=1
    def _vehicles(self,ws,mode,dry,result):
        s=result['vehiculos']
        for row,d in rows(ws):
            s['processed']+=1; rut=text(d.get('cliente_rut')).upper(); plate=text(d.get('patente')).replace('-','').replace(' ','').upper()
            client=self.db.scalar(select(Cliente).where(Cliente.rut==rut))
            if not client or not plate: self._issue(result,'VEHICULOS',row,None,'cliente_rut válido y patente son obligatorios.'); continue
            obj=self.db.scalar(select(Vehiculo).where(Vehiculo.patente==plate)); vin=text(d.get('vin')) or None
            values={'cliente_id':client.id,'patente':plate,'vin':vin,'marca':text(d.get('marca')),'modelo':text(d.get('modelo')),'anio':int(d['anio']) if d.get('anio') not in (None,'') else None,'tipo_vehiculo':text(d.get('tipo_vehiculo')) or None,'combustible':text(d.get('combustible')) or None,'kilometraje':int(d.get('kilometraje') or 0),'color':text(d.get('color')) or None,'motor':text(d.get('numero_motor')) or None,'observaciones':text(d.get('observaciones')) or None,'activo':boolean(d.get('activo'))}
            if not values['marca'] or not values['modelo']: self._issue(result,'VEHICULOS',row,None,'Marca y modelo son obligatorios.'); continue
            s['valid']+=1
            if obj:
                if mode=='ACTUALIZAR':
                    for k,v in values.items(): setattr(obj,k,v)
                    s['updated']+=1
                else:s['skipped']+=1
            else:self.db.add(Vehiculo(**values)); s['created']+=1
    def _parts(self,ws,mode,dry,result):
        s=result['repuestos']
        for row,d in rows(ws):
            s['processed']+=1; code=text(d.get('codigo')); name=text(d.get('nombre'))
            if not code or not name: self._issue(result,'REPUESTOS',row,None,'Código y nombre son obligatorios.'); continue
            obj=self.db.scalar(select(Repuesto).where(Repuesto.codigo==code)); values={'codigo':code,'nombre':name,'descripcion':text(d.get('descripcion')) or None,'categoria':text(d.get('categoria')) or None,'marca':text(d.get('marca')) or None,'proveedor':text(d.get('proveedor')) or None,'unidad':text(d.get('unidad')) or 'UN','costo':float(d.get('costo') or 0),'precio':float(d.get('precio_venta') or 0),'stock':float(d.get('stock') or 0),'stock_minimo':float(d.get('stock_minimo') or 0),'stock_maximo':float(d['stock_maximo']) if d.get('stock_maximo') not in (None,'') else None,'ubicacion':text(d.get('ubicacion')) or None,'compatibilidad':text(d.get('compatibilidad')) or None,'lote_serie':text(d.get('lote_serie')) or None,'activo':boolean(d.get('activo'))}
            s['valid']+=1
            if obj:
                if mode=='ACTUALIZAR':
                    for k,v in values.items(): setattr(obj,k,v)
                    s['updated']+=1
                else:s['skipped']+=1
            else:self.db.add(Repuesto(**values)); s['created']+=1
