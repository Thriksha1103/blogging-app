from flask import Flask, render_template, request, redirect, session
from models import db, User, Post, Follow
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///microblog.db'
db.init_app(app)

@app.before_first_request
def create_tables():
    db.create_all()

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect('/login')
    user = User.query.get(session['user_id'])
    followed_ids = [f.followed_id for f in user.following]
    posts = Post.query.filter(Post.user_id.in_(followed_ids)).order_by(Post.timestamp.desc()).all()
    return render_template('index.html', posts=posts, user=user)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        user = User(username=request.form['username'], password=request.form['password'])
        db.session.add(user)
        db.session.commit()
        return redirect('/login')
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'], password=request.form['password']).first()
        if user:
            session['user_id'] = user.id
            return redirect('/')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/login')

@app.route('/post', methods=['POST'])
def post():
    if 'user_id' in session:
        content = request.form['content']
        post = Post(content=content, user_id=session['user_id'], timestamp=datetime.now())
        db.session.add(post)
        db.session.commit()
    return redirect('/')

@app.route('/user/<int:user_id>')
def profile(user_id):
    user = User.query.get(user_id)
    posts = Post.query.filter_by(user_id=user_id).order_by(Post.timestamp.desc()).all()
    is_following = Follow.query.filter_by(follower_id=session['user_id'], followed_id=user_id).first()
    return render_template('profile.html', user=user, posts=posts, is_following=is_following)

@app.route('/follow/<int:user_id>')
def follow(user_id):
    if 'user_id' in session and user_id != session['user_id']:
        follow = Follow(follower_id=session['user_id'], followed_id=user_id)
        db.session.add(follow)
        db.session.commit()
    return redirect(f'/user/{user_id}')

@app.route('/unfollow/<int:user_id>')
def unfollow(user_id):
    follow = Follow.query.filter_by(follower_id=session['user_id'], followed_id=user_id).first()
    if follow:
        db.session.delete(follow)
        db.session.commit()
    return redirect(f'/user/{user_id}')

if __name__ == '__main__':
    app.run(debug=True)