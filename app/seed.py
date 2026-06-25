from app.extensions import db
from app.models import Department, Category, User, InventoryItem, InventoryRequest, RequestLog

def seed_data():
    """Seeds default departments, categories, users, items, and requests."""
    print("Database seeding started...")
    
    # 1. Seed Departments
    dept_it = Department.query.filter_by(name='Bilgi İşlem').first()
    if not dept_it:
        dept_it = Department(name='Bilgi İşlem', description='IT and Hardware support')
        db.session.add(dept_it)
        
    dept_hr = Department.query.filter_by(name='İnsan Kaynakları').first()
    if not dept_hr:
        dept_hr = Department(name='İnsan Kaynakları', description='HR and operations')
        db.session.add(dept_hr)
        
    dept_proc = Department.query.filter_by(name='Satın Alma').first()
    if not dept_proc:
        dept_proc = Department(name='Satın Alma', description='Purchasing department')
        db.session.add(dept_proc)

    # Flush to get IDs
    db.session.flush()

    # 2. Seed Categories
    cat_elec = Category.query.filter_by(name='Elektronik').first()
    if not cat_elec:
        cat_elec = Category(name='Elektronik', description='Laptops, projectors, cables, etc.')
        db.session.add(cat_elec)
        
    cat_office = Category.query.filter_by(name='Ofis Malzemesi').first()
    if not cat_office:
        cat_office = Category(name='Ofis Malzemesi', description='Chairs, desks, office items.')
        db.session.add(cat_office)
        
    cat_stationery = Category.query.filter_by(name='Kırtasiye').first()
    if not cat_stationery:
        cat_stationery = Category(name='Kırtasiye', description='Papers, pens, markers, etc.')
        db.session.add(cat_stationery)

    db.session.flush()

    # 3. Seed Users
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@gazi.edu.tr',
            role='admin',
            department=dept_it
        )
        admin.set_password('adminpassword')
        db.session.add(admin)

    manager = User.query.filter_by(username='manager').first()
    if not manager:
        manager = User(
            username='manager',
            email='manager@gazi.edu.tr',
            role='inventory_manager',
            department=dept_proc
        )
        manager.set_password('managerpassword')
        db.session.add(manager)

    user = User.query.filter_by(username='user').first()
    if not user:
        user = User(
            username='user',
            email='user@gazi.edu.tr',
            role='user',
            department=dept_hr
        )
        user.set_password('userpassword')
        db.session.add(user)

    db.session.flush()

    # 4. Seed Inventory Items
    item_proj = InventoryItem.query.filter_by(name='Projeksiyon Cihazı').first()
    if not item_proj:
        item_proj = InventoryItem(
            name='Projeksiyon Cihazı',
            description='Epson XGA meeting room projector.',
            category=cat_elec,
            quantity=5,
            critical_stock_level=2,
            location='Depo A - Raf 3'
        )
        db.session.add(item_proj)

    item_laptop = InventoryItem.query.filter_by(name='ThinkPad L14').first()
    if not item_laptop:
        item_laptop = InventoryItem(
            name='ThinkPad L14',
            description='Lenovo ThinkPad Intel i5 16GB RAM laptop.',
            category=cat_elec,
            quantity=15,
            critical_stock_level=5,
            location='Depo A - Raf 1'
        )
        db.session.add(item_laptop)

    item_chair = InventoryItem.query.filter_by(name='Ortopedik Ofis Koltuğu').first()
    if not item_chair:
        item_chair = InventoryItem(
            name='Ortopedik Ofis Koltuğu',
            description='Ergonomic office chair with lumbar support.',
            category=cat_office,
            quantity=3,
            critical_stock_level=4, # This will trigger "critical stock" level warning
            location='Depo B - Kat 2'
        )
        db.session.add(item_chair)

    item_paper = InventoryItem.query.filter_by(name='A4 Fotokopi Kağıdı').first()
    if not item_paper:
        item_paper = InventoryItem(
            name='A4 Fotokopi Kağıdı',
            description='80gr A4 copy paper (Double A).',
            category=cat_stationery,
            quantity=0, # Out of stock
            critical_stock_level=10,
            location='Depo C - Dolap 2'
        )
        db.session.add(item_paper)

    db.session.commit()
    print("Database seeding completed successfully.")
