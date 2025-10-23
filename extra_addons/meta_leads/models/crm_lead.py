from odoo import models, fields


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    meta_leadgen_id = fields.Char(string='Meta Leadgen ID', index=True)
    meta_page_id = fields.Char(string='Meta Page ID', index=True)
    meta_form_id = fields.Char(string='Meta Form ID', index=True)
    meta_raw_payload = fields.Text(string='Meta Raw Payload')
