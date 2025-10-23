{
    "name": "Meta Leads",
    "summary": "Manage leads coming from Meta (Facebook/Instagram) and map them to sales teams/users",
    "version": "18.0.1.0.0",
    "author": "Your Company",
    "license": "LGPL-3",
    "website": "https://example.com",
    "category": "CRM",
    "depends": ["crm"],
    "data": [
        "security/ir.model.access.csv",
        "views/mapping_views.xml",
        "views/crm_lead_views.xml",
        "views/menu.xml"
    ],
    "installable": True,
    "application": True
}
{
    'name': 'Meta Leads',
    'version': '1.0.0',
    'summary': 'Manage Meta (Facebook) Lead Ads in Odoo CRM',
    'description': 'Adds dedicated views, fields, and assignment rules for Facebook Lead Ads. Includes mapping of Page/Form to Sales Team and Salesperson.',
    'category': 'Sales/CRM',
    'author': 'Local Dev',
    'depends': ['crm'],
    'data': [
        'security/ir.model.access.csv',
        'views/mapping_views.xml',
        'views/crm_lead_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
