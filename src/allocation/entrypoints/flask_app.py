from datetime import datetime
from flask import Flask, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from allocation.domain import model
from allocation.adapters import orm
from allocation.service_layer import services, unit_of_work

import debugpy
import os

# Solo escuchamos en proceso principal (no recarga)
if os.getenv("WERKZEUG_RUN_MAIN") != "true":
    try:
        debugpy.listen(("0.0.0.0", 5678))
        print("✅ debugpy listening on 5678")
    except Exception as e:
        print(f"❌ debugpy failed: {e}")
app = Flask(__name__)
orm.start_mappers()


@app.route("/")
def hello():
    return "Hello World"


@app.route("/add_batch", methods=["POST"])
def add_batch():
    eta = request.json["eta"]
    if eta is not None:
        eta = datetime.fromisoformat(eta).date()
    services.add_batch(
        request.json["ref"],
        request.json["sku"],
        request.json["qty"],
        eta,
        unit_of_work.SqlAlchemyUnitOfWork(),
    )
    return "OK", 201


@app.route("/allocate", methods=["POST"])
def allocate_endpoint():
    try:
        batchref = services.allocate(
            request.json["orderid"],
            request.json["sku"],
            request.json["qty"],
            unit_of_work.SqlAlchemyUnitOfWork(),
        )
    except (model.OutOfStock, services.InvalidSku) as e:
        return {"message": str(e)}, 400

    return {"batchref": batchref}, 201
