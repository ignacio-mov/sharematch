from pydantic import RootModel, BaseModel, Field, ConfigDict
from pydantic import BeforeValidator, model_validator, PlainSerializer, FieldSerializationInfo

from datetime import datetime, date

from typing import Annotated
from typing_extensions import Self


DATE_FORMAT = "%d-%b-%Y"
def date_parsing(str_date: str) -> date:
    return datetime.strptime(str_date, DATE_FORMAT).date()

def date_serializing(date_value: date, info: FieldSerializationInfo) -> str:
    if info.mode == "python":
        return date_value
    return date.strftime(DATE_FORMAT)


CustomDate = Annotated[date, BeforeValidator(date_parsing), PlainSerializer(date_serializing)]


class StockEntry(BaseModel):
    fecha: CustomDate               # Date in which the stock is really yours
    cantidad: float                 # Amount of stocks
    precio: float                   # Price PAID per stock (0 if awarded)
    disponibilidad: CustomDate      # When will the stock be available without IRPF taxing
    valor_protected: float | None = Field(default=None, alias="valor")   # If awarded (pirce 0), the value of the awarded stock

    model_config = ConfigDict(serialize_by_alias=True)

    @model_validator(mode='after')
    def check_valor(self) -> Self:
        if self.precio and self.valor_protected:
            raise ValueError('Entry can\'t have "precio" and "valor"')
        return self

    @property
    def valor(self) -> float:
        return self.valor_protected or self.precio

    @valor.setter
    def set_valor(self, value):
        self.valor_protected = value

    @property
    def precio_total(self) -> float:
        return self.cantidad * self.precio
        
    @property
    def plan(self):
        year = self.fecha.year
        if self.fecha.month > 6:
            year += 1
        if not self.precio and self.fecha.month == 6:
            year -=1
        return (year - 1, year)


class Portfolio(RootModel[list[StockEntry]]):

    def __iter__(self):
        return iter(sorted(self.root, key= lambda e: e.fecha))
    
    @property
    def cantidad(self):
        return sum(shares.cantidad for shares in self)

    @property
    def compradas(self):
        return sum(shares.cantidad for shares in self if shares.precio)

    @property
    def poseidas(self):
        return sum(shares.cantidad for shares in self if shares.valor)

    @property
    def precio_total(self):
        return sum(shares.precio_total for shares in self)

    @property
    def precio(self) -> float:
        return self.precio_total / self.compradas

    @property
    def valor_medio(self) -> float:
        return self.valor(0) / self.poseidas

    def valor(self, default=0):
        return sum((shares.valor or default) * shares.cantidad for shares in self)
