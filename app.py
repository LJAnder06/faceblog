from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from model import db, Blogs, User, Comments
import os
from datetime import datetime
from flask_login import LoginManager, login_user, logout_user, login_required, UserMixin, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv(
    'SECRET_KEY','myshittykey')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
db.init_app(app)
with app.app_context():
    db.create_all()

login_manager=LoginManager()
login_manager.init_app(app)
login_manager.login_view='login'
@login_manager.user_loader
def loaduser(userid):
    return db.session.get(User, int(userid))

@app.route('/signup', methods=['GET','POST'])
def register():
    if request.method=='POST':
        user=User(
            username=request.form['username'],
            email=request.form['email'],
            password=request.form['password']
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created')
        return redirect(url_for('login'))
    if request.method=='GET':
        return render_template('signup.html')

@app.route('/post/<int:post_id>', methods=['GET','POST'])
@login_required
def post(post_id):
    post=db.session.get(Blogs,post_id)
    if request.method=='POST':
        text=request.form['text'].strip()
        if text:
            comment=Comments(
                text=text,
                blog=post,
                user=current_user)
            db.session.add(comment)
            db.session.commit()
    return render_template('post.html', post=post)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        user=User.query.filter_by(
            username=request.form['username']
        ).first()
        if user and user.password==request.form['password']:
            login_user(user)
            return redirect(url_for('profile'))
        flash('incorrect credentials')
    return render_template('login.html')

@app.route('/logout', methods=['GET','POST'])
@login_required
def logout():
    if request.method=='POST':
        logout_user()
        return redirect(url_for('home'))
    if request.method=='GET':
        return render_template('logout.html')

@app.route('/')
def home():
    posts = Blogs.query.order_by(Blogs.datetime.desc()).all()
    return render_template('home.html', posts=posts)

@app.route('/profile')
@login_required
def profile():
    posts = Blogs.query.order_by(Blogs.datetime.desc()).all()
    return render_template('profile.html', posts=posts)

@app.route('/addpost', methods=['GET', 'POST'])
@login_required
def addpost():
    if request.method == 'POST':
        try:
            user = current_user
            header = request.form['header']
            tags = request.form['tags']
            blog = request.form['blog']
            newblog = Blogs(
                header=header,
                tags=tags,
                blog=blog,
                user=current_user
            )
            db.session.add(newblog)
            db.session.commit()
            flash(f'Added band: {header}', 'success')
            return redirect(url_for('home'))
        except Exception as e:
            db.session.rollback()
            flash('Error')
    return render_template('addpost.html')

if __name__ == '__main__':
    app.run(debug=True)
