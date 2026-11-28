from flask import request, jsonify
from sqlalchemy import asc, desc
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import app, db
from jwt import generate_jwt, verify_jwt
from model.invocador import Invocador


@app.route("/login", methods=["POST"])
def login():
    body = request.json
    try:
        invocador = Invocador.query.filter_by(email=body['email'], senha=body['senha']).first()
    except (KeyError, TypeError):
        return jsonify({'message': 'Informe email e senha'}), 400

    if not invocador:
        return jsonify({'message': 'Usuario ou senha invalidos'}), 401

    token = generate_jwt({'id': invocador.id, 'nick': invocador.nick})
    return jsonify({'token': token}), 200


@app.route("/invocadores", methods=["GET"])
def list_invocadores():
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
        invocadores = Invocador.query.filter_by(**filter).order_by(order_by).offset(offset).limit(limit).all()
    except SQLAlchemyError:
        return jsonify({'message': 'Parametros de consulta invalidos'}), 400

    if not invocadores:
        return jsonify([]), 200

    status_code = 206 if len(invocadores) == limit else 200

    result = [{'id': inv.id, 'nick': inv.nick, 'email': inv.email, 'elo': inv.elo} for inv in invocadores]

    return jsonify(result), status_code


@app.route("/invocadores/<int:id>", methods=["GET"])
def get_invocador(id):
    invocador = Invocador.query.filter_by(id=id).first()
    if not invocador:
        return jsonify({'message': 'Invocador nao encontrado'}), 404

    result = {'id': invocador.id, 'nick': invocador.nick, 'email': invocador.email, 'elo': invocador.elo}
    return jsonify(result), 200


@app.route("/invocadores", methods=["POST"])
def create_invocador():
    body = request.json

    try:
        invocador = Invocador(
            nick=body['nick'],
            email=body['email'],
            senha=body['senha'],
            elo=body['elo']
        )
        db.session.add(invocador)
        db.session.commit()
    except (KeyError, TypeError):
        return jsonify({'message': 'Campos obrigatorios: nick, email, senha, elo'}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Nick ou email ja cadastrado'}), 409

    result = {'id': invocador.id, 'nick': invocador.nick, 'email': invocador.email, 'elo': invocador.elo}
    return jsonify(result), 201


@app.route("/invocadores/<int:id>", methods=["PUT"])
def update_invocador(id):
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    invocador = Invocador.query.filter_by(id=id).first()
    if not invocador:
        return jsonify({'message': 'Invocador nao encontrado'}), 404

    body = request.json
    try:
        invocador.nick = body['nick']
        invocador.email = body['email']
        invocador.senha = body['senha']
        invocador.elo = body['elo']
        db.session.commit()
    except (KeyError, TypeError):
        db.session.rollback()
        return jsonify({'message': 'Campos obrigatorios: nick, email, senha, elo'}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Nick ou email ja cadastrado'}), 409

    result = {'id': invocador.id, 'nick': invocador.nick, 'email': invocador.email, 'elo': invocador.elo}
    return jsonify(result), 200


@app.route("/invocadores/<int:id>", methods=["DELETE"])
def delete_invocador(id):
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    invocador = Invocador.query.filter_by(id=id).first()
    if not invocador:
        return jsonify({'message': 'Invocador nao encontrado'}), 404

    db.session.delete(invocador)
    db.session.commit()

    return jsonify({}), 204
