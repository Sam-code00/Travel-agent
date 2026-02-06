from flask import Flask, render_template
from config import Config
from models import db, User
from flask_login import LoginManager
from flask_migrate import Migrate
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    
    login = LoginManager(app)
    login.login_view = 'auth.login'

    @login.user_loader
    def load_user(id):
        return User.query.get(int(id))

    # Create instance folder if needed
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Register blueprints
    from routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp)
    
    from routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    # Temporary route for testing setup
    @app.route('/')
    def index():
        return "TravelAI Backend Running!"

    return app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
