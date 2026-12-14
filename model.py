from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin

db = SQLAlchemy()

class Blogs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    user = db.relationship('User',back_populates='posts')
    header = db.Column(db.String(200), nullable=False)
    tags = db.Column(db.String(200), nullable=False)
    image = db.Column(db.String(200), nullable=True)
    blog = db.Column(db.Text, nullable=False)
    datetime = db.Column(db.DateTime(),nullable=False,default=datetime.now)
    comments = db.relationship('Comments',back_populates='blog',cascade='all, delete-orphan')

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username=db.Column(db.String(200), nullable=False, unique=True)
    email=db.Column(db.String(200), nullable=False, unique=True)
    password=db.Column(db.String(200), nullable=False)
    posts=db.relationship('Blogs',back_populates='user',cascade='all, delete-orphan')
    comments = db.relationship('Comments',back_populates='user',cascade='all, delete-orphan')

class Comments(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    text=db.Column(db.Text, nullable=False)
    date=db.Column(db.DateTime,default=datetime.now,nullable=False)
    userid=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    blogid=db.Column(db.Integer,db.ForeignKey('blogs.id'),nullable=False)
    user=db.relationship('User', back_populates='comments')
    blog=db.relationship('Blogs', back_populates='comments')