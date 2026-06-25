from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.inventory import inventory_bp
from app.inventory.forms import InventoryItemForm, CategoryForm
from app.models import InventoryItem, Category
from app.decorators import role_required

@inventory_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('q', '', type=str)
    category_filter = request.args.get('category_id', '', type=str)
    stock_filter = request.args.get('stock_status', '', type=str)
    
    # Base query
    query = InventoryItem.query
    
    # Search filter
    if search_query:
        query = query.filter(
            (InventoryItem.name.ilike(f'%{search_query}%')) | 
            (InventoryItem.description.ilike(f'%{search_query}%'))
        )
        
    # Category filter
    if category_filter and category_filter != 'all':
        try:
            cat_id = int(category_filter)
            query = query.filter(InventoryItem.category_id == cat_id)
        except ValueError:
            pass
            
    # Stock status filter
    if stock_filter:
        if stock_filter == 'critical':
            query = query.filter(InventoryItem.quantity <= InventoryItem.critical_stock_level)
        elif stock_filter == 'out_of_stock':
            query = query.filter(InventoryItem.quantity == 0)
        elif stock_filter == 'normal':
            query = query.filter(InventoryItem.quantity > InventoryItem.critical_stock_level)
            
    # Pagination
    pagination = query.order_by(InventoryItem.name).paginate(page=page, per_page=10, error_out=False)
    items = pagination.items
    
    categories = Category.query.order_by(Category.name).all()
    
    return render_template(
        'inventory/index.html',
        items=items,
        pagination=pagination,
        categories=categories,
        search_query=search_query,
        category_filter=category_filter,
        stock_filter=stock_filter
    )

@inventory_bp.route('/<int:item_id>')
@login_required
def detail(item_id):
    item = InventoryItem.query.get_or_404(item_id)
    return render_template('inventory/detail.html', item=item)

@inventory_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('inventory_manager', 'admin')
def add_item():
    form = InventoryItemForm()
    
    # Populate categories
    categories = Category.query.order_by(Category.name).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]
    
    if not form.category_id.choices:
        flash('Lütfen önce bir kategori oluşturun.', 'warning')
        return redirect(url_for('inventory.categories'))
        
    if form.validate_on_submit():
        item = InventoryItem(
            name=form.name.data,
            description=form.description.data,
            category_id=form.category_id.data,
            quantity=form.quantity.data,
            critical_stock_level=form.critical_stock_level.data,
            location=form.location.data
        )
        db.session.add(item)
        db.session.commit()
        flash(f'"{item.name}" başarıyla eklendi.', 'success')
        return redirect(url_for('inventory.index'))
        
    return render_template('inventory/form.html', title='Yeni Ürün Ekle', form=form)

@inventory_bp.route('/edit/<int:item_id>', methods=['GET', 'POST'])
@login_required
@role_required('inventory_manager', 'admin')
def edit_item(item_id):
    item = InventoryItem.query.get_or_404(item_id)
    form = InventoryItemForm(obj=item)
    
    # Populate categories
    categories = Category.query.order_by(Category.name).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]
    
    if form.validate_on_submit():
        item.name = form.name.data
        item.description = form.description.data
        item.category_id = form.category_id.data
        item.quantity = form.quantity.data
        item.critical_stock_level = form.critical_stock_level.data
        item.location = form.location.data
        
        db.session.commit()
        flash(f'"{item.name}" başarıyla güncellendi.', 'success')
        return redirect(url_for('inventory.detail', item_id=item.id))
        
    return render_template('inventory/form.html', title='Ürünü Düzenle', form=form, item=item)

@inventory_bp.route('/categories', methods=['GET', 'POST'])
@login_required
@role_required('inventory_manager', 'admin')
def categories():
    form = CategoryForm()
    if form.validate_on_submit():
        # Check if category already exists
        existing = Category.query.filter_by(name=form.name.data).first()
        if existing:
            flash('Bu kategori zaten mevcut.', 'danger')
        else:
            cat = Category(name=form.name.data, description=form.description.data)
            db.session.add(cat)
            db.session.commit()
            flash(f'"{cat.name}" kategorisi başarıyla eklendi.', 'success')
            return redirect(url_for('inventory.categories'))
            
    all_categories = Category.query.order_by(Category.name).all()
    return render_template('inventory/categories.html', form=form, categories=all_categories)
