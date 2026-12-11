{
    "name": "Invoice Report with Negative Credit Notes",
    "version": "18.0.1.0.0",
    "category": "Accounting",
    "summary": "Optional invoice printing with negative credit note amounts",
    "author": "zvERP.com",
    "website": "https://www.zverp.com",
    "license": "AGPL-3",
    "depends": ["account", "web"],
    "data": [
        "report/report_invoice_templates.xml",
        "report/ir_actions_report.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "account_invoice_report_negative/static/src/js/action_menus.js",
        ],
        "web.assets_unit_tests": [
            "account_invoice_report_negative/static/tests/**/*.test.js",
        ],
    },
    "installable": True,
    "application": False,
}
