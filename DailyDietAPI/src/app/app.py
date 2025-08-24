from flask import Flask, request, jsonify
from sqlalchemy import inspect
from src.db import db
from src.models.snack import Snack   # importa o model ANTES do create_all

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

def to_bool(v):
 
    if v is None:
        return None
    return str(v).strip().lower() in {"true", "1", "yes", "y", "t"}

@app.route("/__schema")
def schema():
    insp = inspect(db.engine)
    tables = insp.get_table_names()
    cols = {t: [f"{c['name']}:{c['type']}" for c in insp.get_columns(t)] for t in tables}
    return {"tables": tables, "columns": cols}, 200


refeicoes = []
refeicoes_id = 1

@app.route("/refeicoes", methods=["POST"])
def create_refeicao():
    payload = request.get_json() or {}
    required = ["user_id", "name", "date", "time"]
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return jsonify(error=f"Faltam campos: {', '.join(missing)}"), 400

    try:
        refeicao = Snack(
            user_id=payload["user_id"],
            name=payload["name"],
            date=payload["date"],    # YYYY-MM-DD
            time=payload["time"],    # HH:MM
            dentro_dieta=bool(payload.get("dentro_dieta", True)),
        )
        db.session.add(refeicao)
        db.session.commit()                    
        return jsonify(message="Refeição criada", refeicao=refeicao.to_dict()), 201
    except Exception as e:
        db.session.rollback()             
        return jsonify(error=f"Falha ao salvar: {e}"), 500


@app.route("/refeicoes/<int:id>", methods=["PUT"])
def update_refeicao(id):
    # 
    refeicao = db.session.get(Snack, id)  # SQLAlchemy 2.x
    if refeicao is None:
        return jsonify({"message": "Refeição não encontrada"}), 404

 
    if not request.is_json:
        return jsonify(error="Content-Type deve ser application/json"), 415
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify(error="JSON inválido"), 400

   
    required = ["name", "date", "time", "dentro_dieta"]
    missing = [k for k in required if k not in payload]
    if missing:
        return jsonify(error=f"Campos obrigatórios ausentes: {', '.join(missing)}"), 400


    refeicao.name = payload["name"]
    refeicao.date = payload["date"]
    refeicao.time = payload["time"]
    refeicao.dentro_dieta = bool(payload["dentro_dieta"])

    db.session.commit()

    return jsonify({
        "message": "Refeição atualizada com sucesso",
        "refeicao": refeicao.to_dict()
    }), 200
@app.route("/refeicoes/<int:id>", methods=["DELETE"])
def delete_refeicao(id):
    ref = db.session.get(Snack, id)   
    if ref is None:
        return jsonify({"message": "Refeição não encontrada"}), 404

    db.session.delete(ref)
    db.session.commit()
    return ("", 204)


@app.route("/usuarios/<int:user_id>/refeicoes", methods=["GET"])
def lista_refeicoes_usuarios(user_id):
    dentro = to_bool(request.args.get("dentro_dieta"))  # detalhe: aqui era .args, não .orgs!
    q = Snack.query.filter(Snack.user_id == user_id)
    if dentro is not None:
        q = q.filter(Snack.dentro_dieta == dentro)
    
    itens = q.order_by(Snack.date.desc(), Snack.time.desc()).all()
    return jsonify([i.to_dict() for i in itens]), 200

    


if __name__ == "__main__":
    app.run(debug=True)



















