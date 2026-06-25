from app.extensions import db
from app.models import User, Department, Category, InventoryItem, InventoryRequest, RequestLog

# 1. Kullanıcı Kayıt Testi
def test_user_registration(client, app):
    with app.app_context():
        dept = Department.query.first()
        dept_id = dept.id if dept else 1
        
    response = client.post('/auth/register', data={
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'department_id': dept_id
    }, follow_redirects=True)
    
    assert response.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username='newuser').first()
        assert user is not None
        assert user.email == 'newuser@example.com'


# 2. Şifre Hash Testi
def test_password_hashing(app):
    with app.app_context():
        user = User(username='hashuser', email='hash@example.com')
        user.set_password('mysecretpassword')
        
        assert user.password_hash != 'mysecretpassword'
        assert user.check_password('mysecretpassword') is True
        assert user.check_password('wrongpassword') is False


# 3. Giriş Testi
def test_user_login(client, auth, app):
    with app.app_context():
        user = User(username='loginuser', email='login@example.com', role='user')
        user.set_password('loginpassword')
        db.session.add(user)
        db.session.commit()

    # Attempt login with correct password
    response = auth.login(username='loginuser', password='loginpassword')
    assert b'Dashboard' in response.data or b'Giri\xc5\x9f yapan:' in response.data

    # Attempt login with wrong password
    auth.logout()
    response = auth.login(username='loginuser', password='wrongpassword')
    assert b'Ge\xc3\xa7ersiz kullan\xc4\xb1c\xc4\xb1 ad\xc4\xb1 veya \xc5\x9fifre.' in response.data


# 4. Yetkisiz Erişim Testi
def test_role_based_access_control(client, auth, app):
    with app.app_context():
        # Create normal user and admin user
        user = User(username='normaluser', email='norm@example.com', role='user')
        user.set_password('pass')
        db.session.add(user)
        db.session.commit()

    # Log in as normal user
    auth.login(username='normaluser', password='pass')
    
    # Try accessing admin panel (should be forbidden: 403)
    response = client.get('/admin/users')
    assert response.status_code == 403


# 5. Ürün Oluşturma Testi
def test_item_creation(client, auth, app):
    with app.app_context():
        manager = User(username='mgruser', email='mgr@example.com', role='inventory_manager')
        manager.set_password('pass')
        cat = Category.query.first()
        db.session.add(manager)
        db.session.commit()
        cat_id = cat.id

    auth.login(username='mgruser', password='pass')
    
    response = client.post('/inventory/add', data={
        'name': 'Test Projector',
        'description': 'Meeting room projector',
        'category_id': cat_id,
        'quantity': 10,
        'critical_stock_level': 2,
        'location': 'Shelf A'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    with app.app_context():
        item = InventoryItem.query.filter_by(name='Test Projector').first()
        assert item is not None
        assert item.quantity == 10


# 6. Talep Oluşturma Testi
def test_request_creation(client, auth, app):
    with app.app_context():
        user = User(username='requester', email='req@example.com', role='user')
        user.set_password('pass')
        cat = Category.query.first()
        item = InventoryItem(name='Item to Request', category=cat, quantity=5, critical_stock_level=1)
        db.session.add_all([user, item])
        db.session.commit()
        item_id = item.id

    auth.login(username='requester', password='pass')
    
    response = client.post(f'/requests/create/{item_id}', data={
        'quantity': 2,
        'request_note': 'Need this for project'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    with app.app_context():
        req = InventoryRequest.query.first()
        assert req is not None
        assert req.quantity == 2
        assert req.status == 'pending'


# 7. Stok Kontrol Testi
def test_stock_control(client, auth, app):
    with app.app_context():
        user = User(username='requester2', email='req2@example.com', role='user')
        user.set_password('pass')
        manager = User(username='mgruser2', email='mgr2@example.com', role='inventory_manager')
        manager.set_password('pass')
        
        cat = Category.query.first()
        item = InventoryItem(name='Low Stock Item', category=cat, quantity=2, critical_stock_level=1)
        db.session.add_all([user, manager, item])
        db.session.commit()
        
        # Create request for more than in stock (3 > 2)
        req = InventoryRequest(user_id=user.id, item_id=item.id, quantity=3, status='pending')
        db.session.add(req)
        db.session.commit()
        req_id = req.id

    # Login as manager and try to approve request
    auth.login(username='mgruser2', password='pass')
    response = client.post(f'/requests/{req_id}/approve', follow_redirects=True)
    
    # Check that request status is still pending due to insufficient stock
    with app.app_context():
        req = db.session.get(InventoryRequest, req_id)
        assert req.status == 'pending'
        assert req.item.quantity == 2 # Stock remains unchanged


# 8. Log Testi
def test_request_logging(client, auth, app):
    with app.app_context():
        user = User(username='requester3', email='req3@example.com', role='user')
        user.set_password('pass')
        manager = User(username='mgruser3', email='mgr3@example.com', role='inventory_manager')
        manager.set_password('pass')
        
        cat = Category.query.first()
        item = InventoryItem(name='Stock Item', category=cat, quantity=5, critical_stock_level=1)
        db.session.add_all([user, manager, item])
        db.session.commit()
        
        req = InventoryRequest(user_id=user.id, item_id=item.id, quantity=2, status='pending')
        db.session.add(req)
        db.session.commit()
        req_id = req.id

    auth.login(username='mgruser3', password='pass')
    
    # Approve request (which changes status to approved and triggers log)
    client.post(f'/requests/{req_id}/approve', follow_redirects=True)
    
    with app.app_context():
        logs = RequestLog.query.filter_by(request_id=req_id).all()
        # Expecting at least one log with new_status = approved
        assert len(logs) > 0
        assert logs[-1].new_status == 'approved'
