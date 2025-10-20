"""
Main Flask application with Swagger documentation.
"""

from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from flask_restx import Api
from config import Config
from database import engine, init_db
from models import Base

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize Flask-Migrate
migrate = Migrate(app, Base, directory='migrations')

# Initialize Flask-RESTX for Swagger documentation
api = Api(
    app,
    version='1.0',
    title='DOOH API',
    description='Digital Out-of-Home Platform API with automatic Swagger documentation',
    doc='/docs',  # Swagger UI will be available at /docs
    prefix='/api/v1'  # Version 1 of the API
)

# Register namespaces
from routes.users import api as users_ns
from routes.doohs import api as doohs_ns
from routes.campaigns import api as campaigns_ns
from routes.auth import api as auth_ns

api.add_namespace(users_ns, path='/users')
api.add_namespace(doohs_ns, path='/doohs')
api.add_namespace(campaigns_ns, path='/campaigns')
api.add_namespace(auth_ns, path='/auth')


# Health check endpoint (outside of Swagger)
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return {'status': 'healthy', 'service': 'dooh-backend'}, 200


# Initialize database tables on startup
with app.app_context():
    init_db()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
