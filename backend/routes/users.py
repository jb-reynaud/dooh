from flask import request
from flask_restx import Namespace, Resource, fields
from sqlalchemy.exc import IntegrityError
from datetime import datetime
from models import User, UserRole
from database import SessionLocal
from auth import require_auth, hash_password

# Create namespace
api = Namespace('users', description='User management operations')

# Define Swagger models
user_model = api.model('User', {
    'id': fields.Integer(readonly=True, description='User ID'),
    'pseudo': fields.String(required=True, description='Username', example='john_doe'),
    'email': fields.String(required=True, description='Email address', example='john@example.com'),
    'role': fields.String(required=True, description='User role', enum=['user', 'admin'], example='user'),
    'last_connexion_date': fields.DateTime(description='Last connexion date'),
    'created_at': fields.DateTime(readonly=True, description='Creation date'),
    'updated_at': fields.DateTime(readonly=True, description='Last update date')
})

user_input = api.model('UserInput', {
    'pseudo': fields.String(required=True, description='Username', example='john_doe'),
    'email': fields.String(required=True, description='Email address', example='john@example.com'),
    'role': fields.String(description='User role', enum=['user', 'admin'], default='user', example='user')
})

user_update = api.model('UserUpdate', {
    'pseudo': fields.String(description='Username'),
    'email': fields.String(description='Email address'),
    'role': fields.String(description='User role', enum=['user', 'admin']),
    'last_connexion_date': fields.DateTime(description='Last connexion date')
})


@api.route('')
class UserList(Resource):
    @api.doc('list_users',
             params={'role': 'Filter by role (user or admin)'},
             responses={200: 'Success', 400: 'Invalid role'})
    @api.marshal_list_with(user_model)
    def get(self):
        """List all users with optional filtering"""
        db = SessionLocal()
        try:
            role = request.args.get('role')
            query = db.query(User)

            if role:
                try:
                    user_role = UserRole(role)
                    query = query.filter(User.role == user_role)
                except ValueError:
                    api.abort(400, f'Invalid role: {role}')

            users = query.all()
            return [user.to_dict() for user in users]
        finally:
            db.close()

    @api.doc('create_user', responses={201: 'Created', 400: 'Validation error', 409: 'Conflict (duplicate)'}, security='Bearer')
    @api.expect(user_input)
    @api.marshal_with(user_model, code=201)
    @require_auth
    def post(self, current_user):
        """Create a new user"""
        db = SessionLocal()
        try:
            data = api.payload

            if not data:
                api.abort(400, 'No data provided')

            required_fields = ['pseudo', 'email']
            for field in required_fields:
                if field not in data:
                    api.abort(400, f'Missing required field: {field}')

            role = UserRole.USER
            if 'role' in data:
                try:
                    role = UserRole(data['role'])
                except ValueError:
                    api.abort(400, f'Invalid role: {data["role"]}')

            # Use provided password or generate a default one
            password = data.get('password', 'changeme123')

            user = User(
                pseudo=data['pseudo'],
                email=data['email'],
                password_hash=hash_password(password),
                role=role
            )

            db.add(user)
            db.commit()
            db.refresh(user)

            return user.to_dict(), 201

        except IntegrityError as e:
            db.rollback()
            if 'pseudo' in str(e.orig):
                api.abort(409, 'Pseudo already exists')
            elif 'email' in str(e.orig):
                api.abort(409, 'Email already exists')
            api.abort(409, 'Database integrity error')

        finally:
            db.close()


@api.route('/<int:user_id>')
@api.param('user_id', 'User identifier')
@api.response(404, 'User not found')
class UserResource(Resource):
    @api.doc('get_user')
    @api.marshal_with(user_model)
    def get(self, user_id):
        """Get a user by ID"""
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                api.abort(404, 'User not found')
            return user.to_dict()
        finally:
            db.close()

    @api.doc('update_user', responses={200: 'Success', 404: 'User not found', 409: 'Conflict'}, security='Bearer')
    @api.expect(user_update)
    @api.marshal_with(user_model)
    @require_auth
    def put(self, user_id, current_user):
        """Update a user"""
        db = SessionLocal()
        try:
            data = api.payload
            if not data:
                api.abort(400, 'No data provided')

            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                api.abort(404, 'User not found')

            if 'pseudo' in data:
                user.pseudo = data['pseudo']
            if 'email' in data:
                user.email = data['email']
            if 'role' in data:
                try:
                    user.role = UserRole(data['role'])
                except ValueError:
                    api.abort(400, f'Invalid role: {data["role"]}')
            if 'last_connexion_date' in data:
                if data['last_connexion_date']:
                    try:
                        user.last_connexion_date = datetime.fromisoformat(data['last_connexion_date'])
                    except ValueError:
                        api.abort(400, 'Invalid date format for last_connexion_date')
                else:
                    user.last_connexion_date = None

            user.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(user)

            return user.to_dict()

        except IntegrityError as e:
            db.rollback()
            if 'pseudo' in str(e.orig):
                api.abort(409, 'Pseudo already exists')
            elif 'email' in str(e.orig):
                api.abort(409, 'Email already exists')
            api.abort(409, 'Database integrity error')

        finally:
            db.close()

    @api.doc('delete_user', responses={200: 'Success', 404: 'User not found'}, security='Bearer')
    @require_auth
    def delete(self, user_id, current_user):
        """Delete a user"""
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                api.abort(404, 'User not found')

            db.delete(user)
            db.commit()

            return {'message': 'User deleted successfully'}, 200

        finally:
            db.close()


@api.route('/<int:user_id>/connexion')
@api.param('user_id', 'User identifier')
class UserConnexion(Resource):
    @api.doc('update_connexion', responses={200: 'Success', 404: 'User not found'}, security='Bearer')
    @api.marshal_with(user_model)
    @require_auth
    def post(self, user_id, current_user):
        """Update user's last connexion date to now"""
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                api.abort(404, 'User not found')

            user.last_connexion_date = datetime.utcnow()
            user.updated_at = datetime.utcnow()

            db.commit()
            db.refresh(user)

            return user.to_dict()

        finally:
            db.close()
