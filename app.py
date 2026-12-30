from flask import Flask, send_file
from reportlab.pdfgen import canvas
from azure.identity import ManagedIdentityCredential
from azure.servicebus import ServiceBusClient
from io import BytesIO
import threading
import json
import time

app = Flask(__name__)

NAMESPACE = "sb-banking.servicebus.windows.net"
QUEUE = "statement-requests"


def generate_pdf(request_id="DEMO", account_id="ACC-501"):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 780, "Bank Account Statement")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 750, f"Request: {request_id}")
    pdf.drawString(50, 730, f"Account: {account_id}")

    transactions = [
        "Salary Credit: +5000",
        "Shopping: -250",
        "Transfer: -1000",
        "Grocery: -150",
        "Refund: +100"
    ]

    y = 690
    for transaction in transactions:
        pdf.drawString(50, y, transaction)
        y -= 30

    pdf.save()
    buffer.seek(0)
    return buffer


@app.route("/")
def download_statement():
    return send_file(
        generate_pdf(),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="statement.pdf"
    )


def consume_messages():
    credential = ManagedIdentityCredential()

    while True:
        try:
            with ServiceBusClient(
                fully_qualified_namespace=NAMESPACE,
                credential=credential
            ) as client:

                with client.get_queue_receiver(
                    queue_name=QUEUE,
                    max_wait_time=10
                ) as receiver:

                    print("Listening to Service Bus")

                    for message in receiver:
                        try:
                            data = json.loads(str(message))
                            request_id = data["requestId"]
                            account_id = data["accountId"]

                            print(f"Received: {request_id}")

                            pdf = generate_pdf(
                                request_id, account_id
                            )

                            print(
                                f"PDF generated: {request_id}, "
                                f"{len(pdf.getvalue())} bytes"
                            )

                            receiver.complete_message(message)
                            print(f"Completed: {request_id}")

                        except Exception as error:
                            print(f"Processing failed: {error}")
                            receiver.abandon_message(message)

        except Exception as error:
            print(f"Service Bus error: {error}")
            time.sleep(10)


if __name__ == "__main__":
    threading.Thread(
        target=consume_messages,
        daemon=True
    ).start()

    app.run(host="0.0.0.0", port=8080)
