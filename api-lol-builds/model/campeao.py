from app import db


class Campeao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), unique=True, nullable=False)
    classe = db.Column(db.String(50), nullable=False)
    rota = db.Column(db.String(50), nullable=False)
    tipo_dano = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return '<Campeao %r>' % self.nome
