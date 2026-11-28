from app import db


class Invocador(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nick = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(120), nullable=False)
    elo = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return '<Invocador %r>' % self.nick
