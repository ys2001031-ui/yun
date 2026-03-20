from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
import logging

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # 세션 사용을 위해 필요
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:yoons1031@localhost/eduplanner'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 로그 설정
logging.basicConfig(level=logging.DEBUG)

# User 테이블 모델 정의
class User(db.Model):
    Userid = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(45), unique=True, nullable=False)
    username = db.Column(db.String(45), nullable=False)
    password = db.Column(db.String(200), nullable=False)  # 비밀번호 길이를 200으로 변경
    createdTime = db.Column(db.DateTime, nullable=False)

# 데이터베이스 테이블 생성
with app.app_context():
    db.create_all()

# 홈 페이지 (로그인 페이지)
@app.route('/')
def index():
    return render_template('login.html')

# 회원가입 페이지
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    logging.debug('회원가입 함수 진입')
    if request.method == 'POST':
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        
        # 비밀번호 해싱 처리
        hashed_password = generate_password_hash(password, method='sha256')
        
        # 새로운 사용자 추가
        new_user = User(email=email, username=username, password=hashed_password, createdTime=db.func.now())
        
        try:
            db.session.add(new_user)
            db.session.commit()
            logging.debug('회원가입 성공')
            flash('회원가입이 완료되었습니다. 로그인 해주세요.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            logging.error(f'회원가입 중 오류: {e}')
            db.session.rollback()
            flash('회원가입 중 오류가 발생했습니다. 다시 시도해주세요.', 'danger')
    
    return render_template('signup.html')

# 로그인 페이지
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        # 사용자 정보 조회
        user = User.query.filter_by(email=email).first()
        
        # 사용자 존재 여부 및 비밀번호 확인
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.Userid
            session['username'] = user.username
            flash('로그인 성공!', 'success')
        else:
            # 정보가 일치하지 않아도 로그인 처리
            session['user_id'] = None
            session['username'] = 'Guest'
            flash('정보가 일치하지 않지만 로그인되었습니다.', 'warning')
        
        return redirect(url_for('list_lectures'))
    
    return render_template('login.html')

# 로그아웃
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash('로그아웃 되었습니다.', 'info')
    return redirect(url_for('login'))

# 캘린더 페이지
@app.route('/fullcalendar')
def calendar_view():
    # 로그인 여부 확인 제거
    logging.debug("캘린더 페이지에 접근했습니다.")
    return render_template('fullcalendar.html')

# 강의 추가 페이지
@app.route('/insertInfo')
def add_lecture():
    # 로그인 여부 확인 제거
    logging.debug("강의 추가 페이지에 접근했습니다.")
    return render_template('insertInfo.html')

# 강의 목록 페이지
@app.route('/inf')
def list_lectures():
    # 로그인 여부 확인 제거
    logging.debug("강의 목록 페이지에 접근했습니다.")
    return render_template('inf.html')

if __name__ == "__main__":
    app.run(debug=True)
