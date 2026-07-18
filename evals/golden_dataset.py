"""Hand-written answer key: for each test question, which chunk ids are
actually correct. We can write this confidently because we made up the
sample invoices ourselves -- no guessing about ground truth."""

GOLDEN_QUERIES = [
    {
        "query": "invoice INV-70481",
        "relevant_ids": {
            "invoice_scan.png_header",
            "invoice_scan.png_item0",
            "invoice_scan.png_item1",
        },
    },
    {
        "query": "invoice INV-59027",
        "relevant_ids": {
            "invoice_pdf_digital.pdf_header",
            "invoice_pdf_digital.pdf_item0",
            "invoice_pdf_digital.pdf_item1",
        },
    },
    {
        "query": "what did we buy to protect worker safety on site",
        "relevant_ids": {
            "invoice_scan.png_item0",  # Safety helmets
            "invoice_scan.png_item1",  # First aid kits
        },
    },
    {
        "query": "how much did the junction boxes cost",
        "relevant_ids": {
            "invoice_pdf_digital.pdf_item1",  # Junction boxes
        },
    },
]
