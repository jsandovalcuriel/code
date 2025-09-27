from flask import Flask, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import config
import model
import orm
import repository
import services
import debugpy
import os

# Solo escuchamos en proceso principal (no recarga)
if os.getenv("WERKZEUG_RUN_MAIN") != "true":
    try:
        debugpy.listen(("0.0.0.0", 5678))
        print("✅ debugpy listening on 5678")
    except Exception as e:
        print(f"❌ debugpy failed: {e}")

orm.start_mappers()
get_session = sessionmaker(bind=create_engine(config.get_postgres_uri()))
app = Flask(__name__)


@app.route("/")
def hello():
    return "Hello World"


@app.route("/allocate", methods=["POST"])
def allocate_endpoint():
    session = get_session()
    repo = repository.SqlAlchemyRepository(session)
    line = model.OrderLine(
        request.json["orderid"],
        request.json["sku"],
        request.json["qty"],
    )

    try:
        batchref = services.allocate(line, repo, session)
    except (model.OutOfStock, services.InvalidSku) as e:
        return {"message": str(e)}, 400

    return {"batchref": batchref}, 201
