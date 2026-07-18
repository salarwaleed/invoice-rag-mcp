from extraction.schema import Invoice


def invoice_to_chunks(invoice: Invoice, source_file: str) -> list[dict]:
    """Chunks per natural section: one header chunk, one chunk per line item.
    Built from the already-structured Invoice (Phase 1's output), not raw text —
    cleaner chunk boundaries than splitting messy text blindly."""
    chunks = [{
        "id": f"{source_file}_header",
        "text": (
            f"Invoice {invoice.invoice_number}, dated {invoice.date}, billed to {invoice.bill_to}. "
            f"Subtotal ${invoice.subtotal}, tax ${invoice.tax}, total due ${invoice.total_due}."
        ),
    }]
    for i, item in enumerate(invoice.line_items):
        chunks.append({
            "id": f"{source_file}_item{i}",
            "text": (
                f"Line item on invoice {invoice.invoice_number}: {item.description}, "
                f"quantity {item.quantity}, unit price ${item.unit_price}, total ${item.total}."
            ),
        })
    return chunks
