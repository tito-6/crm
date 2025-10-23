{
    "name": "Webhooks Bridge",
    "summary": "Expose webhook endpoints for Meta and Google and bridge them into Odoo",
    "version": "18.0.1.0.0",
    "author": "Your Company",
    "license": "LGPL-3",
    "website": "https://example.com",
    "category": "Tools",
    "depends": ["base", "crm"],
    "data": [],
    "installable": True,
    "application": False
}
{
    'name': 'Webhooks Bridge',
    'version': '1.0.0',
    'summary': 'Expose simple webhook endpoints for Meta and Google',
    'description': 'Adds public endpoints /webhooks/meta and /webhooks/google for testing webhooks with ngrok.',
    'category': 'Tools',
    'author': 'Local Dev',
    'depends': ['base', 'crm'],
    'external_dependencies': {
        'python': ['requests'],
    },
    'data': [],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}