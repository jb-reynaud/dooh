"""
Authentication routes for login/logout.
"""

from flask import request
from flask_restx import Namespace, Resource, fields
from datetime import datetime
from models import User
from database import SessionLocal
from auth import hash_password, verify_password, generate_jwt, require_auth

# Create namespace
api = Namespace('auth', description='Authentication operations')

# Define Swagger models
login_model = api.model('Login', {
    'email': fields.String(required=True, description='User email', example='admin@dooh.com'),
    'password': fields.String(required=True, description='User password', example='admin123')
})

auth_response = api.model('AuthResponse', {
    'token': fields.String(description='JWT token'),
    'user': fields.Raw(description='User information')
})

user_info = api.model('UserInfo', {
    'id': fields.Integer(description='User ID'),
    'pseudo': fields.String(description='Username'),
    'email': fields.String(description='Email'),
    'role': fields.String(description='User role')
})


@api.route('/login')
class Login(Resource):
    @api.doc('login')
    @api.expect(login_model)
    @api.response(200, 'Success', auth_response)
    @api.response(401, 'Invalid credentials')
    def post(self):
        """Login with email and password"""
        db = SessionLocal()
        try:
            data = api.payload
            if not data or 'email' not in data or 'password' not in data:
                api.abort(400, 'Email and password are required')

            email = data['email']
            password = data['password']

            # Find user by email
            user = db.query(User).filter(User.email == email).first()
            if not user:
                api.abort(401, 'Invalid email or password')

            # Verify password
            if not verify_password(password, user.password_hash):
                api.abort(401, 'Invalid email or password')

            # Update last connection date
            user.last_connexion_date = datetime.utcnow()
            db.commit()

            # Generate JWT
            token = generate_jwt(user.id, user.email, user.role.value)

            return {
                'token': token,
                'user': {
                    'id': user.id,
                    'pseudo': user.pseudo,
                    'email': user.email,
                    'role': user.role.value
                }
            }, 200

        finally:
            db.close()


@api.route('/me')
class Me(Resource):
    @api.doc('get_current_user', security='Bearer')
    @api.response(200, 'Success', user_info)
    @api.response(401, 'Unauthorized')
    @require_auth
    def get(self, current_user):
        """Get current authenticated user"""
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == current_user['user_id']).first()
            if not user:
                api.abort(404, 'User not found')

            return {
                'id': user.id,
                'pseudo': user.pseudo,
                'email': user.email,
                'role': user.role.value,
                'last_connexion_date': user.last_connexion_date.isoformat() if user.last_connexion_date else None
            }, 200

        finally:
            db.close()


@api.route('/logout')
class Logout(Resource):
    @api.doc('logout')
    @api.response(200, 'Success')
    def post(self):
        """Logout (client-side only, token invalidation handled by client)"""
        return {'message': 'Logged out successfully'}, 200
