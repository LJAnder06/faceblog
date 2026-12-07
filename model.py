from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from flask_login import UserMixin

db = SQLAlchemy()

class Blogs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ##user = 
    header = db.Column(db.String(200), nullable=False)
    tags = db.Column(db.String(200), nullable=False)
    blog = db.Column(db.Text, nullable=False)
    datetime = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username=db.Column(db.String(200), nullable=False, unique=True)
    email=db.Column(db.String(200), nullable=False, unique=True)
    password=db.Column(db.String(200), nullable=False)
