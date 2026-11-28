from app import db


class Build(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    campeao = db.Column(db.String(80), nullable=False)
    item_mitico = db.Column(db.String(100), nullable=False)
    runa_principal = db.Column(db.String(80), nullable=False)
    rota_build = db.Column(db.String(50), nullable=False)
    invocador = db.Column(db.String(80), nullable=False)

    def __repr__(self):
        return '<Build %r>' % self.titulo
