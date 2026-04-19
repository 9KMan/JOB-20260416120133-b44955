from app import create_app, db
from app.models.models import User

app = create_app('development')

with app.app_context():
    db.create_all()
    
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@example.com',
            full_name='System Administrator',
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print('Admin user created: admin / admin123')
    else:
        print('Admin user already exists')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
