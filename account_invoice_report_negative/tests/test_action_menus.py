from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestNegativeInvoiceActionMenus(HttpCase):
    def test_action_menus(self):
        # Load this suite without starting unrelated addons' browser tests.
        suite = self.env.ref("web.qunit_suite")
        suite.arch_db = suite.arch_db.replace(
            "web.qunit_suite_tests", "account_invoice_report_negative.assets_tests"
        )
        self.browser_js(
            "/web/tests?filter=account_invoice_report_negative",
            "",
            login="admin",
            timeout=180,
        )
