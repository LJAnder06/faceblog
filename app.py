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
    if post is None:
        return redirect(url_for('home'))
    if request.method=='POST':
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        text = request.form['text'].strip()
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
    posts = Blogs.query.filter_by(userid=current_user.id).order_by(Blogs.datetime.desc()).all()
    return render_template('profile.html', posts=posts)

@app.route('/addpost', methods=['GET', 'POST'])
@login_required
def addpost():
    if request.method == 'POST':
        try:
            user = current_user
            header = request.form['header']
            tags = request.form['tags']
            imagename = None
            image = request.files.get('image')
            if image and image.filename:
                imagename = image.filename
                os.makedirs('static/uploads', exist_ok=True)
                image.save(os.path.join('static/uploads', imagename))
            else:
                image=None
            blog = request.form['blog']
            newblog = Blogs(
                header=header,
                tags=tags,
                image=imagename,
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

@app.route('/post/<int:post_id>/edit', methods=['GET','POST'])
@login_required
def editpost(post_id):
    post=db.session.get(Blogs, post_id)
    if post is None or post.userid != current_user.id:
        return redirect(url_for('home'))
    if request.method=='POST':
        post.header=request.form['header']
        post.tags=request.form['tags']
        post.blog=request.form['blog']
        db.session.commit()
        return redirect(url_for('post', post_id=post.id))
    return render_template('editpost.html', post=post)

@app.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def deletepost(post_id):
    post=db.session.get(Blogs,post_id)
    if post is not None and post.user==current_user:
        db.session.delete(post)
        db.session.commit()
    return redirect(url_for('profile'))

@app.route('/comment/<int:comment_id>/edit',methods=['GET','POST'])
@login_required
def editcomment(comment_id):
    comment=db.session.get(Comments,comment_id)
    if comment is None or comment.userid !=current_user.id:
        return redirect(url_for('home'))
    if request.method=='POST':
        comment.text=request.form['text'].strip()
        if comment.text:
            db.session.commit()
        return redirect(url_for('post',post_id=comment.blogid))
    return render_template('editcomment.html',comment=comment)

@app.route('/comment/<int:comment_id>/delete',methods=['POST'])
@login_required
def deletecomment(comment_id):
    comment=db.session.get(Comments,comment_id)
    if comment is not None and comment.userid==current_user.id:
        post_id=comment.blogid
        db.session.delete(comment)
        db.session.commit()
        return redirect(url_for('post',post_id=post_id))
    return redirect(url_for('home'))

@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def editprofile():
    if request.method=='POST':
        current_user.username=request.form['username'].strip()
        current_user.email=request.form['email'].strip()
        current_user.password=request.form['password']
        db.session.commit()
        flash('Profile updated')
        return redirect(url_for('profile'))
    return render_template('editprofile.html')

@app.route('/profile/delete',methods=['POST'])
@login_required
def deleteprofile():
    user=db.session.get(User, current_user.id)
    db.session.delete(user)
    db.session.commit()
    logout_user()
    flash('Your account was deleted')
    return redirect(url_for('home'))

if __name__=='__main__':
    app.run(debug=True)
