{
    "name": "KPI Dashboard",
    "version": "18.0.1.0.0",
    "category": "Reporting",
    "summary": "Custom KPI Dashboard for Odoo 18",
    "description": """
        KPI Dashboard Module
        ====================
        Provides customizable KPI dashboards with charts, graphs, and spreadsheets.
    """,
    "author": "Your Company",
    "website": "https://www.yourcompany.com",
    "license": "LGPL-3",
    "depends": ["base", "sales_team", "crm"],
    "data": [
        "security/ir.model.access.csv",
        "views/tt_kpi_dashboard_views.xml",
        "views/menu_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
