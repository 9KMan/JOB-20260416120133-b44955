from flask import Flask
from app.config import config
from app.models import db, login_manager, bcrypt

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.models import User
        return User.query.get(int(user_id))
    
    from app.modules.auth import auth_bp
    from app.modules.procurement import procurement_bp
    from app.modules.goods_receiving import goods_receiving_bp
    from app.modules.production import production_bp
    from app.modules.packaging import packaging_bp
    from app.modules.sales import sales_bp
    from app.modules.financial import financial_bp
    from app.modules.reporting import reporting_bp
    from app.modules.main import main_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(procurement_bp, url_prefix='/api/procurement')
    app.register_blueprint(goods_receiving_bp, url_prefix='/api/goods-receiving')
    app.register_blueprint(production_bp, url_prefix='/api/production')
    app.register_blueprint(packaging_bp, url_prefix='/api/packaging')
    app.register_blueprint(sales_bp, url_prefix='/api/sales')
    app.register_blueprint(financial_bp, url_prefix='/api/financial')
    app.register_blueprint(reporting_bp, url_prefix='/api/reporting')
    
    with app.app_context():
        db.create_all()
    
    return app
