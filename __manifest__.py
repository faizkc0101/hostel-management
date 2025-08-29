# -*- coding: utf-8 -*-
{
    'name': 'Hostel Management',
    'summary': 'Hostel for students',
    'sequence': '-10',
    'description': 'Hostel management for students',
    'author': 'faiz',
    'category': '',
    'website': 'www.google.com',
    'maintainer': 'google',
    'depends': ['base', 'mail','sale_management','contacts','website','website_sale','product'],
    'data': [
        'security/hostel_multi_company_security.xml',
        'security/ir.model.access.csv',

        # 'data/hostel_data_product.xml',
        'data/hostel_facilities_data.xml',
        'data/hostel_room_sequence.xml',
        'data/hostel_room_invoice_template.xml',
        'data/ir_corn_data_action.xml',

        'views/hostel_student_webiste.xml',
        'views/hostel_website_snippet.xml',

        'reports/student_report_action.xml',
        'reports/leave_request_report_action.xml',

        'views/inherite_invoice_from_view.xml',
        'views/hostel_room.xml',
        'views/hostel_students.xml',
        'views/hostel_facilities.xml',
        'views/hostel_leave.xml',
        'views/hostel_cleaning_service.xml',
        'views/hostel_report.xml',
        'views/hostel_leave_request_report.xml',

        'views/website_inherit.xml',

        'views/hostel_menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
           'hostel_management/static/src/js/action_manager.js',
        ],
        'web.assets_frontend':[
            'hostel_management/static/src/js/st_webiste.js',
            'hostel_management/static/src/js/snippet.js',
            'hostel_management/static/src/js/website_inherit.js',
            'hostel_management/static/xml/webiste_snippet.xml',
        ]
    },
    'demo':[
    ],
    'license': 'LGPL-3',
    'application': True,
    'auto_install': True,
    'installable': True,
}