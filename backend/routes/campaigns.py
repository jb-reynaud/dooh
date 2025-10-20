from flask import request
from flask_restx import Namespace, Resource, fields
from datetime import datetime
from sqlalchemy import insert, delete
from models import Campaign, User, Dooh, campaign_dooh_association
from database import SessionLocal
from auth import require_auth

# Create namespace
api = Namespace('campaigns', description='Campaign management operations')

# Define Swagger models
campaign_model = api.model('Campaign', {
    'id': fields.Integer(readonly=True, description='Campaign ID'),
    'asset_url': fields.String(required=True, description='Asset URL', example='https://example.com/video.mp4'),
    'duration': fields.Integer(description='Duration in seconds', example=30),
    'creator_id': fields.Integer(required=True, description='Creator user ID'),
    'created_at': fields.DateTime(readonly=True, description='Creation date'),
    'updated_at': fields.DateTime(readonly=True, description='Last update date')
})

campaign_input = api.model('CampaignInput', {
    'asset_url': fields.String(required=True, description='Asset URL', example='https://example.com/video.mp4'),
    'duration': fields.Integer(description='Duration in seconds', example=30),
    'creator_id': fields.Integer(required=True, description='Creator user ID', example=1)
})

campaign_update = api.model('CampaignUpdate', {
    'asset_url': fields.String(description='Asset URL'),
    'duration': fields.Integer(description='Duration in seconds')
})

dooh_association_input = api.model('DoohAssociationInput', {
    'order': fields.Integer(description='Display order for this campaign on this DOOH', default=0, example=0)
})


@api.route('')
class CampaignList(Resource):
    @api.doc('list_campaigns',
             params={'creator_id': 'Filter by creator ID'},
             responses={200: 'Success'})
    @api.marshal_list_with(campaign_model)
    def get(self):
        """List all campaigns with optional filtering"""
        db = SessionLocal()
        try:
            creator_id = request.args.get('creator_id', type=int)
            query = db.query(Campaign)

            if creator_id:
                query = query.filter(Campaign.creator_id == creator_id)

            campaigns = query.all()
            return [campaign.to_dict() for campaign in campaigns]
        finally:
            db.close()

    @api.doc('create_campaign', responses={201: 'Created', 400: 'Validation error', 404: 'Creator not found'}, security='Bearer')
    @api.expect(campaign_input)
    @api.marshal_with(campaign_model, code=201)
    @require_auth
    def post(self, current_user):
        """Create a new campaign"""
        db = SessionLocal()
        try:
            data = api.payload
            if not data:
                api.abort(400, 'No data provided')

            required_fields = ['asset_url', 'creator_id']
            for field in required_fields:
                if field not in data:
                    api.abort(400, f'Missing required field: {field}')

            creator = db.query(User).filter(User.id == data['creator_id']).first()
            if not creator:
                api.abort(404, 'Creator user not found')

            campaign = Campaign(
                asset_url=data['asset_url'],
                duration=data.get('duration'),
                creator_id=data['creator_id']
            )

            db.add(campaign)
            db.commit()
            db.refresh(campaign)

            return campaign.to_dict(), 201

        finally:
            db.close()


@api.route('/<int:campaign_id>')
@api.param('campaign_id', 'Campaign identifier')
@api.response(404, 'Campaign not found')
class CampaignResource(Resource):
    @api.doc('get_campaign')
    @api.marshal_with(campaign_model)
    def get(self, campaign_id):
        """Get a campaign by ID"""
        db = SessionLocal()
        try:
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                api.abort(404, 'Campaign not found')
            return campaign.to_dict()
        finally:
            db.close()

    @api.doc('update_campaign', responses={200: 'Success', 404: 'Campaign not found'}, security='Bearer')
    @api.expect(campaign_update)
    @api.marshal_with(campaign_model)
    @require_auth
    def put(self, campaign_id, current_user):
        """Update a campaign"""
        db = SessionLocal()
        try:
            data = api.payload
            if not data:
                api.abort(400, 'No data provided')

            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                api.abort(404, 'Campaign not found')

            if 'asset_url' in data:
                campaign.asset_url = data['asset_url']
            if 'duration' in data:
                campaign.duration = data['duration']

            campaign.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(campaign)

            return campaign.to_dict()

        finally:
            db.close()

    @api.doc('delete_campaign', responses={200: 'Success', 404: 'Campaign not found'}, security='Bearer')
    @require_auth
    def delete(self, campaign_id, current_user):
        """Delete a campaign"""
        db = SessionLocal()
        try:
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                api.abort(404, 'Campaign not found')

            db.delete(campaign)
            db.commit()

            return {'message': 'Campaign deleted successfully'}, 200

        finally:
            db.close()


@api.route('/<int:campaign_id>/doohs/<int:dooh_id>')
@api.param('campaign_id', 'Campaign identifier')
@api.param('dooh_id', 'DOOH identifier')
class CampaignDoohAssociation(Resource):
    @api.doc('add_dooh_to_campaign',
             responses={200: 'Success', 404: 'Not found', 409: 'Already associated'}, security='Bearer')
    @api.expect(dooh_association_input)
    @require_auth
    def post(self, campaign_id, dooh_id, current_user):
        """Associate a DOOH with a campaign"""
        db = SessionLocal()
        try:
            data = api.payload or {}
            order = data.get('order', 0)

            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                api.abort(404, 'Campaign not found')

            dooh = db.query(Dooh).filter(Dooh.id == dooh_id).first()
            if not dooh:
                api.abort(404, 'Dooh not found')

            if dooh in campaign.doohs:
                api.abort(409, 'Dooh already associated with this campaign')

            # Insert with order
            stmt = insert(campaign_dooh_association).values(
                campaign_id=campaign_id,
                dooh_id=dooh_id,
                order=order
            )
            db.execute(stmt)

            campaign.updated_at = datetime.utcnow()
            db.commit()

            return {'message': 'Dooh associated with campaign successfully', 'order': order}, 200

        finally:
            db.close()

    @api.doc('remove_dooh_from_campaign',
             responses={200: 'Success', 404: 'Not found'}, security='Bearer')
    @require_auth
    def delete(self, campaign_id, dooh_id, current_user):
        """Remove a DOOH from a campaign"""
        db = SessionLocal()
        try:
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                api.abort(404, 'Campaign not found')

            dooh = db.query(Dooh).filter(Dooh.id == dooh_id).first()
            if not dooh:
                api.abort(404, 'Dooh not found')

            if dooh not in campaign.doohs:
                api.abort(404, 'Dooh not associated with this campaign')

            # Delete association
            stmt = delete(campaign_dooh_association).where(
                campaign_dooh_association.c.campaign_id == campaign_id,
                campaign_dooh_association.c.dooh_id == dooh_id
            )
            db.execute(stmt)

            campaign.updated_at = datetime.utcnow()
            db.commit()

            return {'message': 'Dooh removed from campaign successfully'}, 200

        finally:
            db.close()

    @api.doc('update_dooh_campaign_order',
             responses={200: 'Success', 404: 'Not found'}, security='Bearer')
    @api.expect(dooh_association_input)
    @require_auth
    def put(self, campaign_id, dooh_id, current_user):
        """Update the order of a DOOH for a campaign"""
        db = SessionLocal()
        try:
            data = api.payload
            if not data or 'order' not in data:
                api.abort(400, 'Order is required')

            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                api.abort(404, 'Campaign not found')

            dooh = db.query(Dooh).filter(Dooh.id == dooh_id).first()
            if not dooh:
                api.abort(404, 'Dooh not found')

            if dooh not in campaign.doohs:
                api.abort(404, 'Dooh not associated with this campaign')

            # Update order in association table
            from sqlalchemy import update
            stmt = update(campaign_dooh_association).where(
                campaign_dooh_association.c.campaign_id == campaign_id,
                campaign_dooh_association.c.dooh_id == dooh_id
            ).values(order=data['order'])
            db.execute(stmt)

            campaign.updated_at = datetime.utcnow()
            db.commit()

            return {'message': 'Order updated successfully', 'order': data['order']}, 200

        finally:
            db.close()
