"""
Shared extension instances.

Extensions are created here but NOT initialised with an app.
Initialisation happens inside the application factory (create_app)
so that each app instance gets its own properly-scoped extensions.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_socketio import SocketIO

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
socketio = SocketIO(cors_allowed_origins="*")
