from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.requests import requests_bp
from app.requests.forms import RequestForm, ActionForm, RejectionForm
from app.models import InventoryRequest, InventoryItem, RequestLog
from app.decorators import role_required

def log_status_change(req, old_status, new_status, note=None):
    log = RequestLog(
        request_id=req.id,
        changed_by=current_user.id,
        old_status=old_status,
        new_status=new_status,
        note=note
    )
    db.session.add(log)

@requests_bp.route('/my')
@login_required
def my_requests():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '', type=str)
    
    query = InventoryRequest.query.filter_by(user_id=current_user.id)
    
    if status_filter and status_filter != 'all':
        query = query.filter_by(status=status_filter)
        
    pagination = query.order_by(InventoryRequest.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    requests_list = pagination.items
    
    return render_template(
        'requests/my.html',
        requests=requests_list,
        pagination=pagination,
        status_filter=status_filter
    )

@requests_bp.route('/all')
@login_required
@role_required('inventory_manager', 'admin')
def all_requests():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '', type=str)
    
    query = InventoryRequest.query
    
    if status_filter and status_filter != 'all':
        query = query.filter_by(status=status_filter)
        
    pagination = query.order_by(InventoryRequest.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    requests_list = pagination.items
    
    return render_template(
        'requests/all.html',
        requests=requests_list,
        pagination=pagination,
        status_filter=status_filter
    )

@requests_bp.route('/create/<int:item_id>', methods=['GET', 'POST'])
@login_required
def create(item_id):
    item = InventoryItem.query.get_or_404(item_id)
    form = RequestForm()
    
    if form.validate_on_submit():
        qty = form.quantity.data
        
        # Warnings for stock limits
        warning_msg = None
        if qty > item.quantity:
            warning_msg = f"Uyarı: Talep ettiğiniz miktar ({qty}), mevcut stok miktarından ({item.quantity}) fazladır! Talep yine de oluşturuldu ancak stok yetersizliği nedeniyle onaylanamayabilir."
            
        req = InventoryRequest(
            user_id=current_user.id,
            item_id=item.id,
            quantity=qty,
            status='pending',
            request_note=form.request_note.data
        )
        
        db.session.add(req)
        db.session.flush() # Get req.id for log
        
        # Log request creation
        log_status_change(req, None, 'pending', note="Talep oluşturuldu.")
        
        db.session.commit()
        
        if warning_msg:
            flash(warning_msg, 'warning')
        else:
            flash('Talep başarıyla oluşturuldu.', 'success')
            
        return redirect(url_for('requests.my_requests'))
        
    return render_template('requests/create.html', form=form, item=item)

@requests_bp.route('/<int:request_id>', methods=['GET'])
@login_required
def detail(request_id):
    req = InventoryRequest.query.get_or_404(request_id)
    
    # Check authorization
    if not current_user.is_manager and req.user_id != current_user.id:
        abort(403)
        
    cancel_form = ActionForm()
    approve_form = ActionForm()
    deliver_form = ActionForm()
    reject_form = RejectionForm()
    
    # Fetch log history
    logs = RequestLog.query.filter_by(request_id=req.id).order_by(RequestLog.created_at.asc()).all()
    
    return render_template(
        'requests/detail.html',
        req=req,
        logs=logs,
        cancel_form=cancel_form,
        approve_form=approve_form,
        deliver_form=deliver_form,
        reject_form=reject_form
    )

@requests_bp.route('/<int:request_id>/approve', methods=['POST'])
@login_required
@role_required('inventory_manager', 'admin')
def approve(request_id):
    req = InventoryRequest.query.get_or_404(request_id)
    form = ActionForm()
    
    if form.validate_on_submit():
        if req.status != 'pending':
            flash('Yalnızca bekleyen (pending) talepler onaylanabilir.', 'danger')
            return redirect(url_for('requests.detail', request_id=req.id))
            
        # Business logic: Check if stock is sufficient
        if req.item.quantity < req.quantity:
            flash(f"Stok yetersiz! Mevcut stok: {req.item.quantity}, Talep edilen: {req.quantity}", 'danger')
            return redirect(url_for('requests.detail', request_id=req.id))
            
        # Deduct quantity from stock
        req.item.quantity -= req.quantity
        old_status = req.status
        req.status = 'approved'
        
        # Log status change
        log_status_change(req, old_status, 'approved', note="Talep onaylandı ve stok bloke edildi.")
        
        db.session.commit()
        flash('Talep onaylandı.', 'success')
        
    return redirect(url_for('requests.detail', request_id=req.id))

@requests_bp.route('/<int:request_id>/reject', methods=['POST'])
@login_required
@role_required('inventory_manager', 'admin')
def reject(request_id):
    req = InventoryRequest.query.get_or_404(request_id)
    form = RejectionForm()
    
    if form.validate_on_submit():
        if req.status != 'pending':
            flash('Yalnızca bekleyen (pending) talepler reddedilebilir.', 'danger')
            return redirect(url_for('requests.detail', request_id=req.id))
            
        old_status = req.status
        req.status = 'rejected'
        req.manager_note = form.manager_note.data
        
        # Log status change
        log_status_change(req, old_status, 'rejected', note=f"Talep reddedildi. Açıklama: {form.manager_note.data}")
        
        db.session.commit()
        flash('Talep reddedildi.', 'warning')
        
    return redirect(url_for('requests.detail', request_id=req.id))

@requests_bp.route('/<int:request_id>/deliver', methods=['POST'])
@login_required
@role_required('inventory_manager', 'admin')
def deliver(request_id):
    req = InventoryRequest.query.get_or_404(request_id)
    form = ActionForm()
    
    if form.validate_on_submit():
        if req.status != 'approved':
            flash('Yalnızca onaylanmış (approved) talepler teslim edildi olarak işaretlenebilir.', 'danger')
            return redirect(url_for('requests.detail', request_id=req.id))
            
        old_status = req.status
        req.status = 'delivered'
        
        # Log status change
        log_status_change(req, old_status, 'delivered', note="Talep teslim edildi.")
        
        db.session.commit()
        flash('Talep teslim edildi olarak işaretlendi.', 'success')
        
    return redirect(url_for('requests.detail', request_id=req.id))

@requests_bp.route('/<int:request_id>/cancel', methods=['POST'])
@login_required
def cancel(request_id):
    req = InventoryRequest.query.get_or_404(request_id)
    form = ActionForm()
    
    if form.validate_on_submit():
        # Check permission: User must own the request, or be manager/admin
        if not current_user.is_manager and req.user_id != current_user.id:
            abort(403)
            
        if req.status != 'pending':
            flash('Yalnızca bekleyen (pending) talepler iptal edilebilir.', 'danger')
            return redirect(url_for('requests.detail', request_id=req.id))
            
        old_status = req.status
        req.status = 'cancelled'
        
        # Log status change
        log_status_change(req, old_status, 'cancelled', note="Talep kullanıcı tarafından iptal edildi.")
        
        db.session.commit()
        flash('Talep başarıyla iptal edildi.', 'info')
        
    return redirect(url_for('requests.detail', request_id=req.id))
