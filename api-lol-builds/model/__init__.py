from app import app, db
from model.invocador import *
from model.campeao import *
from model.build import *


with app.app_context():
    db.create_all()
