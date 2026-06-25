from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.auth import auth_bp
from app.auth.forms import LoginForm, RegistrationForm
from app.models import User, Department

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    form = RegistrationForm()
    
    # Populate departments dynamically
    departments = Department.query.order_by(Department.name).all()
    form.department_id.choices = [(d.id, d.name) for d in departments]
    
    # If no departments exist in database yet (e.g. initial run), add a dummy option
    if not form.department_id.choices:
        form.department_id.choices = [(-1, 'Varsayılan Departman')]
        
    if form.validate_on_submit():
        dept_id = form.department_id.data
        if dept_id == -1:
            dept_id = None
            
        user = User(
            username=form.username.data,
            email=form.email.data,
            department_id=dept_id,
            role='user' # Default role for self-registration
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Kaydınız başarıyla tamamlandı! Giriş yapabilirsiniz.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html', title='Kayıt Ol', form=form)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Geçersiz kullanıcı adı veya şifre.', 'danger')
            return redirect(url_for('auth.login'))
            
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        # Simple security check to make sure next_page is a relative path
        if not next_page or not next_page.startswith('/'):
            next_page = url_for('main.dashboard')
        return redirect(next_page)
        
    return render_template('auth/login.html', title='Giriş Yap', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Oturum kapatıldı.', 'info')
    return redirect(url_for('auth.login'))
