from flask import Flask, send_file
from reportlab.pdfgen import canvas
from io import BytesIO

app = Flask(__name__)

@app.route("/")
def statement():
    pdf = BytesIO()
    c = canvas.Canvas(pdf)

    c.drawString(50, 800, "BANK ACCOUNT STATEMENT")
    c.drawString(50, 775, "Customer: Demo Customer")

    transactions = [
        "01-Dec   Salary       +5000",
        "02-Dec   Shopping      -200",
        "03-Dec   Transfer      -500",
        "04-Dec   Grocery       -100",
        "05-Dec   Refund        +150"
    ]

    for i, txn in enumerate(transactions):
        c.drawString(50, 740 - i * 25, txn)

    c.save()
    pdf.seek(0)

    return send_file(pdf, mimetype="application/pdf",
                     as_attachment=True,
                     download_name="statement.pdf")

app.run(host="0.0.0.0", port=8080)
