from flask import request, jsonify
from sqlalchemy import asc, desc
from sqlalchemy.exc import SQLAlchemyError

from app import app, db
from jwt import verify_jwt
from model.build import Build


@app.route("/builds", methods=["GET"])
def list_builds():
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
        builds = Build.query.filter_by(**filter).order_by(order_by).offset(offset).limit(limit).all()
    except SQLAlchemyError:
        return jsonify({'message': 'Parametros de consulta invalidos'}), 400

    if not builds:
        return jsonify([]), 200

    status_code = 206 if len(builds) == limit else 200

    result = [{
        'id': b.id,
        'titulo': b.titulo,
        'campeao': b.campeao,
        'item_mitico': b.item_mitico,
        'runa_principal': b.runa_principal,
        'rota_build': b.rota_build,
        'invocador': b.invocador
    } for b in builds]

    return jsonify(result), status_code


@app.route("/builds/<int:id>", methods=["GET"])
def get_build(id):
    build = Build.query.filter_by(id=id).first()
    if not build:
        return jsonify({'message': 'Build nao encontrada'}), 404

    result = {
        'id': build.id,
        'titulo': build.titulo,
        'campeao': build.campeao,
        'item_mitico': build.item_mitico,
        'runa_principal': build.runa_principal,
        'rota_build': build.rota_build,
        'invocador': build.invocador
    }
    return jsonify(result), 200


@app.route("/builds", methods=["POST"])
def create_build():
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    body = request.json

    try:
        build = Build(
            titulo=body['titulo'],
            campeao=body['campeao'],
            item_mitico=body['item_mitico'],
            runa_principal=body['runa_principal'],
            rota_build=body['rota_build'],
            invocador=body['invocador']
        )
        db.session.add(build)
        db.session.commit()
    except (KeyError, TypeError):
        return jsonify({'message': 'Campos obrigatorios: titulo, campeao, item_mitico, runa_principal, rota_build, invocador'}), 400

    result = {
        'id': build.id,
        'titulo': build.titulo,
        'campeao': build.campeao,
        'item_mitico': build.item_mitico,
        'runa_principal': build.runa_principal,
        'rota_build': build.rota_build,
        'invocador': build.invocador
    }
    return jsonify(result), 201


@app.route("/builds/<int:id>", methods=["PUT"])
def update_build(id):
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    build = Build.query.filter_by(id=id).first()
    if not build:
        return jsonify({'message': 'Build nao encontrada'}), 404

    body = request.json
    try:
        build.titulo = body['titulo']
        build.campeao = body['campeao']
        build.item_mitico = body['item_mitico']
        build.runa_principal = body['runa_principal']
        build.rota_build = body['rota_build']
        build.invocador = body['invocador']
        db.session.commit()
    except (KeyError, TypeError):
        db.session.rollback()
        return jsonify({'message': 'Campos obrigatorios: titulo, campeao, item_mitico, runa_principal, rota_build, invocador'}), 400

    result = {
        'id': build.id,
        'titulo': build.titulo,
        'campeao': build.campeao,
        'item_mitico': build.item_mitico,
        'runa_principal': build.runa_principal,
        'rota_build': build.rota_build,
        'invocador': build.invocador
    }
    return jsonify(result), 200


@app.route("/builds/<int:id>", methods=["DELETE"])
def delete_build(id):
    token = request.headers.get('Authorization')
    if not token or not verify_jwt(token):
        return jsonify({'message': 'Nao autorizado'}), 401

    build = Build.query.filter_by(id=id).first()
    if not build:
        return jsonify({'message': 'Build nao encontrada'}), 404

    db.session.delete(build)
    db.session.commit()

    return jsonify({}), 204
