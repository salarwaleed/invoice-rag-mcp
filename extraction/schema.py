from pydantic import BaseModel


class LineItem(BaseModel):
    description: str
    quantity: int | None = None
    unit_price: float | None = None
    total: float | None = None


class Invoice(BaseModel):
    invoice_number: str | None = None
    date: str | None = None
    bill_to: str | None = None
    line_items: list[LineItem] = []
    subtotal: float | None = None
    tax: float | None = None
    total_due: float | None = None
