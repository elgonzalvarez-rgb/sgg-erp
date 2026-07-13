from fastapi import Depends

from sqlalchemy.orm import Session

from app.database.database import get_db


class RouterBase:

    @staticmethod
    def db():

        return Depends(get_db)