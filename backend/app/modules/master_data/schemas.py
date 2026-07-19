from pydantic import BaseModel
class ImportIssue(BaseModel): sheet:str; row:int; field:str|None=None; message:str
class ImportSummary(BaseModel): processed:int=0; valid:int=0; created:int=0; updated:int=0; skipped:int=0; rejected:int=0
class ImportResult(BaseModel): dry_run:bool; mode:str; clientes:ImportSummary; vehiculos:ImportSummary; repuestos:ImportSummary; issues:list[ImportIssue]=[]
