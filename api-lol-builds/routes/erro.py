from flask import jsonify

from app import app


@app.errorhandler(400)
def bad_request(e):
    return jsonify({'message': 'Requisicao invalida'}), 400


@app.errorhandler(404)
def not_found(e):
    return jsonify({'message': 'Recurso nao encontrado'}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({'message': 'Metodo nao permitido'}), 405


@app.errorhandler(415)
def unsupported_media_type(e):
    return jsonify({'message': 'O corpo da requisicao deve ser JSON'}), 415


@app.errorhandler(500)
def internal_server_error(e):
    return jsonify({'message': 'Erro interno no servidor'}), 500
