# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from werkzeug.wrappers import Response
import logging
import os
import json
import requests

_logger = logging.getLogger(__name__)

class WebhooksController(http.Controller):

    @http.route(['/webhooks/meta'], type='http', auth='public', methods=['GET', 'POST'], csrf=False)
    def meta_webhook(self, **kwargs):
        _logger.info('meta_webhook called method=%s kwargs=%s', request.httprequest.method, kwargs)
        
        # Facebook/Meta verification handshake
        if request.httprequest.method == 'GET':
            hub_mode = kwargs.get('hub.mode')
            hub_challenge = kwargs.get('hub.challenge')
            hub_verify_token = kwargs.get('hub.verify_token')
            
            expected_token = os.environ.get('META_WEBHOOK_VERIFY_TOKEN', 'my_secure_meta_webhook_token_2024')
            
            if hub_mode == 'subscribe' and hub_challenge and hub_verify_token == expected_token:
                _logger.info('Meta webhook verification SUCCESS, responding with challenge=%s', hub_challenge)
                return hub_challenge
            else:
                _logger.warning('Meta webhook verification FAILED - mode=%s token_match=%s', hub_mode, hub_verify_token == expected_token)
                return Response('Forbidden', status=403)

        # Log POST payload
        try:
            raw = request.httprequest.get_data()
            _logger.info('Meta webhook payload: %s', raw[:2000])
            
            # Parse the webhook data
            data = json.loads(raw)
            
            # Process lead generation webhooks
            if data.get('object') == 'page':
                for entry in data.get('entry', []):
                    for change in entry.get('changes', []):
                        if change.get('field') == 'leadgen':
                            leadgen_value = change.get('value', {})
                            leadgen_id = leadgen_value.get('leadgen_id')
                            page_id = leadgen_value.get('page_id')
                            form_id = leadgen_value.get('form_id')
                            
                            if leadgen_id:
                                _logger.info('Processing leadgen_id=%s from page=%s form=%s', leadgen_id, page_id, form_id)
                                # Pass raw payload for storage on lead record
                                self._fetch_and_create_lead(leadgen_id, page_id=page_id, form_id=form_id, raw_payload=raw.decode('utf-8', errors='ignore'))
                            
        except Exception as e:
            _logger.exception('Error processing Meta webhook payload: %s', e)
        _logger.info('Meta webhook default OK response')
        return 'OK'

    def _fetch_and_create_lead(self, leadgen_id, page_id=None, form_id=None, raw_payload=None):
        """Fetch lead data from Meta Graph API and create in Odoo CRM"""
        try:
            # Get Meta credentials from environment
            app_id = os.environ.get('META_APP_ID')
            app_secret = os.environ.get('META_APP_SECRET')
            
            if not app_id or not app_secret:
                _logger.error('META_APP_ID or META_APP_SECRET not configured')
                return
            
            # Get app access token
            access_token = f"{app_id}|{app_secret}"
            
            # Fetch lead data from Graph API
            graph_url = f"https://graph.facebook.com/v24.0/{leadgen_id}"
            params = {'access_token': access_token}
            
            _logger.info('Fetching lead data from Graph API: %s', graph_url)
            response = requests.get(graph_url, params=params, timeout=10)
            response.raise_for_status()
            
            lead_data = response.json()
            _logger.info('Received lead data: %s', lead_data)
            
            # Extract lead information
            field_data = {item['name']: item['values'][0] for item in lead_data.get('field_data', [])}

            # Determine lead name
            lead_name = field_data.get('full_name') or field_data.get('name') or (
                (field_data.get('first_name') or '') + ' ' + (field_data.get('last_name') or '')
            ).strip() or 'Lead from Meta'
            
            # Create lead in Odoo CRM
            lead_vals = {
                'name': lead_name,
                'contact_name': lead_name,
                'email_from': field_data.get('email', ''),
                'phone': field_data.get('phone_number', ''),
                'description': f"Lead from Meta Form\nForm ID: {lead_data.get('form_id')}\nCreated: {lead_data.get('created_time')}\n\nFull data: {json.dumps(field_data, indent=2)}",
                'source_id': request.env.ref('utm.utm_source_facebook').id if request.env.ref('utm.utm_source_facebook', False) else False,
            }

            # Add meta fields only if present on model (module installed)
            try:
                lead_model = request.env['crm.lead']
                if 'meta_leadgen_id' in lead_model._fields:
                    lead_vals.update({
                        'meta_leadgen_id': leadgen_id or lead_data.get('id'),
                        'meta_page_id': page_id or lead_data.get('page_id'),
                        'meta_form_id': form_id or lead_data.get('form_id'),
                        'meta_raw_payload': raw_payload or json.dumps(lead_data),
                    })
            except Exception:
                pass

            # Optional: assignment based on mapping rules if module installed
            try:
                mapping_model = request.env['meta.lead.mapping'].sudo()
                mapping = mapping_model.search([('active', '=', True), ('form_id', '=', lead_vals['meta_form_id'])], limit=1)
                if not mapping and lead_vals['meta_page_id']:
                    mapping = mapping_model.search([('active', '=', True), ('page_id', '=', lead_vals['meta_page_id']), ('form_id', '=', False)], limit=1)
                if not mapping:
                    mapping = mapping_model.search([('active', '=', True), ('page_id', '=', False), ('form_id', '=', False)], limit=1)

                if mapping:
                    if mapping.team_id:
                        lead_vals['team_id'] = mapping.team_id.id
                    if mapping.user_id:
                        lead_vals['user_id'] = mapping.user_id.id
            except Exception as e:
                _logger.debug('Meta mapping not applied (module not installed or other issue): %s', e)
            
            # Create the lead
            lead = request.env['crm.lead'].sudo().create(lead_vals)
            _logger.info('Created CRM lead id=%s for leadgen_id=%s', lead.id, leadgen_id)
            
        except requests.exceptions.RequestException as e:
            _logger.exception('Error fetching lead from Meta Graph API: %s', e)
        except Exception as e:
            _logger.exception('Error creating CRM lead: %s', e)

    @http.route(['/webhooks/google'], type='http', auth='public', methods=['GET', 'POST'], csrf=False)
    def google_webhook(self, **kwargs):
        _logger.info('google_webhook called method=%s kwargs=%s', request.httprequest.method, kwargs)
        # Some Google webhook setups may require a validation key via GET for testing
        if request.httprequest.method == 'GET':
            _logger.info('Google webhook GET verification params: %s', kwargs)
            return 'OK'

        # Log POST payload
        try:
            raw = request.httprequest.get_data()
            _logger.info('Google webhook payload: %s', raw[:2000])
        except Exception as e:
            _logger.exception('Error reading Google webhook payload: %s', e)
        _logger.info('Google webhook default OK response')
        return 'OK'
