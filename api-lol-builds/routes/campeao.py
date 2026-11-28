from flask import request, jsonify
from sqlalchemy import asc, desc
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import app, db
from jwt import verify_jwt
from model.campeao import Campeao


@app.route("/campeoes", methods=["GET"])
def list_campeoes():
    query_params = request.args

    page = query_params.get('page', default=0, type=int)
    limit = query_params.get('limit', default=10, type=int)
    offset = page * limit

    filter = {}
    ignored_fields = ['page', 'limit', 'sort_by', 'sort_direction']
    for field, value in query_params.items():
        if field not in ignored_fields:
            filter[field] = value

    sort_by = query_params.get('sort_by', default='id', type=str)
    sort_direction = query_params.get('sort_direction', default='asc', type=str)

    order_by = asc(sort_by) if sort_direction == 'asc' else desc(sort_by)

    try:
        campeoes = Campeao.query.filter_by(**filter).order_by(order_by).offset(offset).limit(limit).all()
    except SQLAlchemyError:
        return jsonify({'message': 'Parametros de consulta invalidos'}), 400

    if not campeoes:
        return jsonify([]), 200

    status_code = 206 if len(campeoes) == limit else 200

    result = [{'id': c.id, 'nome': c.nome, 'classe': c.classe, 'rota': c.rota, 'tipo_dano': c.tipo_dano} for c in campeoes]

    return jsonify(result), status_code


@app.route("/campeoes/<int:id>", methods=["GET"])
def get_campeao(id):
    campeao = Campeao.query.filter_by(id=id).first()
    if not campeao:
        return jsonify({'message': 'Campeao nao encontrado'}), 404

    result = {'id': campeao.id, 'nome': campeao.nome, 'classe': campeao.classe, 'rota': campeao.rota, 'tipo_dano': campeao.tipo_dano}
    return jsonify(result), 200


@app.route("/campeoes", methods=["POST"])
def create_campeao():
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    body = request.json

    try:
        campeao = Campeao(
            nome=body['nome'],
            classe=body['classe'],
            rota=body['rota'],
            tipo_dano=body['tipo_dano']
        )
        db.session.add(campeao)
        db.session.commit()
    except (KeyError, TypeError):
        return jsonify({'message': 'Campos obrigatorios: nome, classe, rota, tipo_dano'}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Campeao ja cadastrado'}), 409

    result = {'id': campeao.id, 'nome': campeao.nome, 'classe': campeao.classe, 'rota': campeao.rota, 'tipo_dano': campeao.tipo_dano}
    return jsonify(result), 201


@app.route("/campeoes/<int:id>", methods=["PUT"])
def update_campeao(id):
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    campeao = Campeao.query.filter_by(id=id).first()
    if not campeao:
        return jsonify({'message': 'Campeao nao encontrado'}), 404

    body = request.json
    try:
        campeao.nome = body['nome']
        campeao.classe = body['classe']
        campeao.rota = body['rota']
        campeao.tipo_dano = body['tipo_dano']
        db.session.commit()
    except (KeyError, TypeError):
        db.session.rollback()
        return jsonify({'message': 'Campos obrigatorios: nome, classe, rota, tipo_dano'}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Campeao ja cadastrado'}), 409

    result = {'id': campeao.id, 'nome': campeao.nome, 'classe': campeao.classe, 'rota': campeao.rota, 'tipo_dano': campeao.tipo_dano}
    return jsonify(result), 200


@app.route("/campeoes/<int:id>", methods=["DELETE"])
def delete_campeao(id):
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    campeao = Campeao.query.filter_by(id=id).first()
    if not campeao:
        return jsonify({'message': 'Campeao nao encontrado'}), 404

    db.session.delete(campeao)
    db.session.commit()

    return jsonify({}), 204
