from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import current_user
from app import db
from app.admin import admin_bp
from app.admin.forms import EditUserRoleForm
from app.models import User, RequestLog

@admin_bp.before_request
def restrict_to_admin():
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    if current_user.role != 'admin':
        abort(403)

@admin_bp.route('/users')
def users_list():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('q', '', type=str)
    
    query = User.query
    if search_query:
        query = query.filter(
            (User.username.ilike(f'%{search_query}%')) |
            (User.email.ilike(f'%{search_query}%'))
        )
        
    pagination = query.order_by(User.username).paginate(page=page, per_page=10, error_out=False)
    users = pagination.items
    
    return render_template(
        'admin/users.html',
        users=users,
        pagination=pagination,
        search_query=search_query
    )

@admin_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from changing their own role (safety rule)
    if user.id == current_user.id:
        flash('Kendi rolünüzü değiştiremezsiniz.', 'warning')
        return redirect(url_for('admin.users_list'))
        
    form = EditUserRoleForm(obj=user)
    if form.validate_on_submit():
        user.role = form.role.data
        db.session.commit()
        flash(f'"{user.username}" kullanıcısının rolü "{user.role}" olarak güncellendi.', 'success')
        return redirect(url_for('admin.users_list'))
        
    return render_template('admin/edit_user.html', form=form, user=user)

@admin_bp.route('/logs')
def audit_logs():
    page = request.args.get('page', 1, type=int)
    
    pagination = RequestLog.query.order_by(RequestLog.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    logs = pagination.items
    
    return render_template(
        'admin/logs.html',
        logs=logs,
        pagination=pagination
    )
