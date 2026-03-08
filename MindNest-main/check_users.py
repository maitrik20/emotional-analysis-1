import os
from app import app, db
from models.db_models import User

with app.app_context():
    users = User.query.all()
    print("Users in DB (summary):")
    for u in users:
        print(f"{u.email} : {u.password}")
