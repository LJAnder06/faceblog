from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from model import db, Blogs
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv(
    'SECRET_KEY','myshittykey')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
db.init_app(app)
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/addpost', methods=['GET', 'POST'])
def addpost():
    if request.method == 'POST':
        try:
            header = request.form['header']
            tags = request.form['tags']
            blog = request.form['blog']
            datetime = request.form['datetime']
            newblog = Blogs(
                header=header,
                tags=tags,
                blog=blog,
                datetime=datetime
            )
            db.session.add(newblog)
            db.session.commit()
            flash(f'Added band: {header}', 'success')
            return redirect(url_for('home'))
        except Exception as e:
            db.session.rollback()
            flash('Error adding post!', 'danger')
    return render_template('addpost.html')

if __name__ == '__main__':
    app.run(debug=True)
