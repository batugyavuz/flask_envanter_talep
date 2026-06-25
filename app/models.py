from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db

def utc_now():
    return datetime.now(timezone.utc)

class Department(db.Model):
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Relationships
    users = db.relationship('User', back_populates='department', lazy=True)

    def __repr__(self):
        return f"<Department {self.name}>"


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user') # 'user', 'inventory_manager', 'admin'
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    
    # Relationships
    department = db.relationship('Department', back_populates='users')
    requests = db.relationship('InventoryRequest', back_populates='user', lazy=True)
    logs = db.relationship('RequestLog', back_populates='modifier', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_manager(self):
        return self.role in ['inventory_manager', 'admin']

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Relationships
    items = db.relationship('InventoryItem', back_populates='category', lazy=True)

    def __repr__(self):
        return f"<Category {self.name}>"


class InventoryItem(db.Model):
    __tablename__ = 'inventory_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    critical_stock_level = db.Column(db.Integer, nullable=False, default=0)
    location = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)
    
    # Check Constraint to prevent negative quantity
    __table_args__ = (
        db.CheckConstraint('quantity >= 0', name='check_quantity_non_negative'),
    )
    
    # Relationships
    category = db.relationship('Category', back_populates='items')
    requests = db.relationship('InventoryRequest', back_populates='item', lazy=True)

    @property
    def is_critical(self):
        return self.quantity <= self.critical_stock_level

    def __repr__(self):
        return f"<InventoryItem {self.name} (Qty: {self.quantity})>"


class InventoryRequest(db.Model):
    __tablename__ = 'inventory_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('inventory_items.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending') # 'pending', 'approved', 'rejected', 'delivered', 'cancelled'
    request_note = db.Column(db.Text, nullable=True)
    manager_note = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)
    
    # Check Constraint to ensure quantity requested is positive
    __table_args__ = (
        db.CheckConstraint('quantity > 0', name='check_request_qty_positive'),
    )
    
    # Relationships
    user = db.relationship('User', back_populates='requests')
    item = db.relationship('InventoryItem', back_populates='requests')
    logs = db.relationship('RequestLog', back_populates='request', cascade='all, delete-orphan', lazy=True)

    def __repr__(self):
        return f"<InventoryRequest {self.id} User:{self.user_id} Item:{self.item_id} Qty:{self.quantity} Status:{self.status}>"


class RequestLog(db.Model):
    __tablename__ = 'request_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('inventory_requests.id'), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    old_status = db.Column(db.String(20), nullable=True)
    new_status = db.Column(db.String(20), nullable=False)
    note = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    
    # Relationships
    request = db.relationship('InventoryRequest', back_populates='logs')
    modifier = db.relationship('User', back_populates='logs')

    def __repr__(self):
        return f"<RequestLog Request:{self.request_id} Status:{self.old_status}->{self.new_status}>"
