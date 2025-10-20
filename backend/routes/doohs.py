from flask import request
from flask_restx import Namespace, Resource, fields
from datetime import datetime
from sqlalchemy import select
from models import Dooh, User, Campaign, campaign_dooh_association
from database import SessionLocal
from auth import require_auth

# Create namespace
api = Namespace('doohs', description='DOOH display management operations')

# Define Swagger models
dooh_model = api.model('Dooh', {
    'id': fields.Integer(readonly=True, description='DOOH ID'),
    'name': fields.String(required=True, description='Display name', example='Display Downtown'),
    'creator_id': fields.Integer(required=True, description='Creator user ID'),
    'created_at': fields.DateTime(readonly=True, description='Creation date'),
    'updated_at': fields.DateTime(readonly=True, description='Last update date')
})

dooh_input = api.model('DoohInput', {
    'name': fields.String(required=True, description='Display name', example='Display Downtown'),
    'creator_id': fields.Integer(required=True, description='Creator user ID', example=1)
})

dooh_update = api.model('DoohUpdate', {
    'name': fields.String(description='Display name')
})

campaign_with_order_model = api.model('CampaignWithOrder', {
    'id': fields.Integer(readonly=True, description='Campaign ID'),
    'asset_url': fields.String(description='Asset URL'),
    'duration': fields.Integer(description='Duration in seconds'),
    'order': fields.Integer(description='Display order'),
    'creator_id': fields.Integer(description='Creator user ID'),
    'created_at': fields.DateTime(readonly=True, description='Creation date'),
    'updated_at': fields.DateTime(readonly=True, description='Last update date')
})


@api.route('')
class DoohList(Resource):
    @api.doc('list_doohs',
             params={'creator_id': 'Filter by creator ID'},
             responses={200: 'Success'})
    @api.marshal_list_with(dooh_model)
    def get(self):
        """List all DOOH displays with optional filtering"""
        db = SessionLocal()
        try:
            creator_id = request.args.get('creator_id', type=int)
            query = db.query(Dooh)

            if creator_id:
                query = query.filter(Dooh.creator_id == creator_id)

            doohs = query.all()
            return [dooh.to_dict() for dooh in doohs]
        finally:
            db.close()

    @api.doc('create_dooh', responses={201: 'Created', 400: 'Validation error', 404: 'Creator not found'}, security='Bearer')
    @api.expect(dooh_input)
    @api.marshal_with(dooh_model, code=201)
    @require_auth
    def post(self, current_user):
        """Create a new DOOH display"""
        db = SessionLocal()
        try:
            data = api.payload
            if not data:
                api.abort(400, 'No data provided')

            required_fields = ['name', 'creator_id']
            for field in required_fields:
                if field not in data:
                    api.abort(400, f'Missing required field: {field}')

            creator = db.query(User).filter(User.id == data['creator_id']).first()
            if not creator:
                api.abort(404, 'Creator user not found')

            dooh = Dooh(
                name=data['name'],
                creator_id=data['creator_id']
            )

            db.add(dooh)
            db.commit()
            db.refresh(dooh)

            return dooh.to_dict(), 201

        finally:
            db.close()


@api.route('/<int:dooh_id>')
@api.param('dooh_id', 'DOOH identifier')
@api.response(404, 'DOOH not found')
class DoohResource(Resource):
    @api.doc('get_dooh')
    @api.marshal_with(dooh_model)
    def get(self, dooh_id):
        """Get a DOOH display by ID"""
        db = SessionLocal()
        try:
            dooh = db.query(Dooh).filter(Dooh.id == dooh_id).first()
            if not dooh:
                api.abort(404, 'Dooh not found')
            return dooh.to_dict()
        finally:
            db.close()

    @api.doc('update_dooh', responses={200: 'Success', 404: 'DOOH not found'}, security='Bearer')
    @api.expect(dooh_update)
    @api.marshal_with(dooh_model)
    @require_auth
    def put(self, dooh_id, current_user):
        """Update a DOOH display"""
        db = SessionLocal()
        try:
            data = api.payload
            if not data:
                api.abort(400, 'No data provided')

            dooh = db.query(Dooh).filter(Dooh.id == dooh_id).first()
            if not dooh:
                api.abort(404, 'Dooh not found')

            if 'name' in data:
                dooh.name = data['name']

            dooh.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(dooh)

            return dooh.to_dict()

        finally:
            db.close()

    @api.doc('delete_dooh', responses={200: 'Success', 404: 'DOOH not found'}, security='Bearer')
    @require_auth
    def delete(self, dooh_id, current_user):
        """Delete a DOOH display"""
        db = SessionLocal()
        try:
            dooh = db.query(Dooh).filter(Dooh.id == dooh_id).first()
            if not dooh:
                api.abort(404, 'Dooh not found')

            db.delete(dooh)
            db.commit()

            return {'message': 'Dooh deleted successfully'}, 200

        finally:
            db.close()


@api.route('/<int:dooh_id>/campaigns')
@api.param('dooh_id', 'DOOH identifier')
@api.response(404, 'DOOH not found')
class DoohCampaigns(Resource):
    @api.doc('get_dooh_campaigns')
    @api.marshal_list_with(campaign_with_order_model)
    def get(self, dooh_id):
        """Get all campaigns for a DOOH display, sorted by order"""
        db = SessionLocal()
        try:
            # Check if DOOH exists
            dooh = db.query(Dooh).filter(Dooh.id == dooh_id).first()
            if not dooh:
                api.abort(404, 'Dooh not found')

            # Get campaigns with order from association table
            stmt = select(
                Campaign,
                campaign_dooh_association.c.order
            ).join(
                campaign_dooh_association,
                Campaign.id == campaign_dooh_association.c.campaign_id
            ).where(
                campaign_dooh_association.c.dooh_id == dooh_id
            ).order_by(
                campaign_dooh_association.c.order.asc()
            )

            results = db.execute(stmt).all()

            # Build response with campaign data + order
            campaigns = []
            for campaign, order in results:
                campaign_dict = campaign.to_dict()
                campaign_dict['order'] = order
                campaigns.append(campaign_dict)

            return campaigns

        finally:
            db.close()
