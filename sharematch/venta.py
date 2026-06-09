from sharematch.model import Portfolio
from typing import Optional

from datetime import date

IRPF = 0.45


# Impuestos y comisiones
COMISION_MINIMA = 15
COMISION_FIJA = 5
PERC_COMISION = 0.3/100
TRAMO_IRPF = 19/100 # Primeros 12kE al 19%

def comision(valor):
    """Comisiones
    - Sales 0,3% of the gross trade value (15 EUR minimum charge)
    - Transfer 20 EUR per Transaction
    - Conversion 2.05% (percentage of gross trade value)
    - Electronic Payment 5 EUR
    - Dividends 0,5% of the gross value of the dividend
    """
    return max(COMISION_MINIMA, valor * PERC_COMISION) + COMISION_FIJA


def venta(portfolio: Portfolio,
          selling_value: float,
          tax_discount:float=IRPF,
          selling_date:Optional[date]=None,
          default_value:float=0
         ) -> float:

    if selling_date is None:
        selling_date = date.today()

    selling_batch = Portfolio(entry for entry in portfolio
                              if entry.fecha <= selling_date)
    
    return _venta_portfolio(selling_batch)


def _venta_portfolio(selling_batch: Portfolio,
          selling_value: float,
          selling_date:date,
          tax_discount:float=IRPF,
          default_value:float=0):

    incomings = selling_batch.cantidad * selling_value
    
    bought_value = selling_batch.valor(default_value)
    benefit_tax = TRAMO_IRPF * max(0, incomings - bought_value)
    
    with_irpf = Portfolio(entry for entry in selling_batch
                          if entry.disponibilidad > selling_date)
    irpf_tax = with_irpf.valor(default_value) * tax_discount
    
    return incomings - benefit_tax - irpf_tax - comision(incomings)


def beneficio(portfolio, selling_value, selling_date=None, tax_discount=IRPF,  default_value=0) -> float:

    if selling_date is None:
        selling_date = date.today()

    selling_batch = Portfolio(entry for entry in portfolio
                              if entry.fecha <= selling_date)

    incoming = _venta_portfolio(selling_batch, selling_value, tax_discount, selling_date, default_value)
    costs = selling_batch.precio_total * (1-tax_discount)
    
    return incoming - costs

