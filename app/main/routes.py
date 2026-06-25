from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from app.main import main_bp
from app.models import InventoryItem, InventoryRequest

@main_bp.route('/')
@main_bp.route('/dashboard')
@login_required
def dashboard():
    total_items = InventoryItem.query.count()
    total_requests = InventoryRequest.query.count()
    
    # Calculate critical stock items (quantity <= critical_stock_level)
    critical_stock_count = InventoryItem.query.filter(
        InventoryItem.quantity <= InventoryItem.critical_stock_level
    ).count()
    
    # Retrieve recent requests based on user role
    if current_user.is_manager:
        recent_requests = InventoryRequest.query.order_by(InventoryRequest.created_at.desc()).limit(5).all()
    else:
        recent_requests = InventoryRequest.query.filter_by(user_id=current_user.id).order_by(
            InventoryRequest.created_at.desc()
        ).limit(5).all()
        
    return render_template(
        'main/dashboard.html',
        total_items=total_items,
        total_requests=total_requests,
        critical_stock_count=critical_stock_count,
        recent_requests=recent_requests
    )
