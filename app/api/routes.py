from flask import jsonify
from flask_login import current_user
from app.api import api_bp
from app.models import InventoryItem, InventoryRequest

@api_bp.route('/items', methods=['GET'])
def get_items():
    items = InventoryItem.query.all()
    results = []
    for item in items:
        # Check critical level status
        status = "available" if item.quantity > 0 else "out_of_stock"
        if item.quantity > 0 and item.quantity <= item.critical_stock_level:
            status = "critical"
            
        results.append({
            "id": item.id,
            "name": item.name,
            "category": item.category.name if item.category else None,
            "quantity": item.quantity,
            "critical_stock_level": item.critical_stock_level,
            "status": status
        })
    return jsonify(results)

@api_bp.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    item = InventoryItem.query.get_or_404(item_id)
    
    status = "available" if item.quantity > 0 else "out_of_stock"
    if item.quantity > 0 and item.quantity <= item.critical_stock_level:
        status = "critical"
        
    return jsonify({
        "id": item.id,
        "name": item.name,
        "description": item.description,
        "category": item.category.name if item.category else None,
        "quantity": item.quantity,
        "critical_stock_level": item.critical_stock_level,
        "location": item.location,
        "status": status
    })

@api_bp.route('/requests/my', methods=['GET'])
def get_my_requests():
    if not current_user.is_authenticated:
        return jsonify({"error": "Oturum açmanız gerekmektedir."}), 401
        
    requests_list = InventoryRequest.query.filter_by(user_id=current_user.id).order_by(
        InventoryRequest.created_at.desc()
    ).all()
    
    results = []
    for req in requests_list:
        results.append({
            "id": req.id,
            "item_name": req.item.name if req.item else None,
            "quantity": req.quantity,
            "status": req.status,
            "request_note": req.request_note,
            "manager_note": req.manager_note,
            "created_at": req.created_at.isoformat()
        })
    return jsonify(results)
