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
        "web.qunit_suite_tests": [
            ("include", "account_invoice_report_negative.assets_tests"),
        ],
        "account_invoice_report_negative.assets_tests": [
            "bus/static/tests/helpers/**/*.js",
            "account_invoice_report_negative/static/tests/action_menus_tests.js",
        ],
    },
    "installable": True,
    "application": False,
}
