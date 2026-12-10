# Copyright 2026 zvERP
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from lxml import etree

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestPartnerListAccountFields(TransactionCase):
    """The contacts list offers the partner account properties as columns."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner_model = cls.env["res.partner"]
        cls.list_view = cls.partner_model.get_view(view_type="list")

    def test_view_inherits_partner_list(self):
        view = self.env.ref("contacts_cuenta_contable.view_partner_tree_inherit")
        self.assertEqual(view.inherit_id, self.env.ref("base.view_partner_tree"))

    def test_account_columns_in_partner_list(self):
        """Both property accounts are optional (hidden by default) columns."""
        arch = etree.fromstring(self.list_view["arch"])
        for field_name, label in (
            ("property_account_receivable_id", "Account Receivable"),
            ("property_account_payable_id", "Account Payable"),
        ):
            fields = arch.xpath(f"//field[@name='{field_name}']")
            self.assertEqual(len(fields), 1, f"{field_name} must appear once")
            self.assertEqual(fields[0].get("optional"), "hide")
            self.assertEqual(fields[0].get("string"), label)
            self.assertIn(field_name, self.list_view["models"]["res.partner"])

    def test_account_columns_show_partner_property_accounts(self):
        """The columns read the partner's own account properties."""
        account_model = self.env["account.account"]
        receivable = account_model.create(
            {
                "name": "Test receivable account",
                "code": "11000001",
                "account_type": "asset_receivable",
                "reconcile": True,
            }
        )
        payable = account_model.create(
            {
                "name": "Test payable account",
                "code": "22000001",
                "account_type": "liability_payable",
                "reconcile": True,
            }
        )
        partner = self.partner_model.create(
            {
                "name": "Partner with own accounts",
                "property_account_receivable_id": receivable.id,
                "property_account_payable_id": payable.id,
            }
        )
        partner.invalidate_recordset()
        values = partner.read(
            ["property_account_receivable_id", "property_account_payable_id"]
        )[0]
        self.assertEqual(values["property_account_receivable_id"][0], receivable.id)
        self.assertEqual(values["property_account_payable_id"][0], payable.id)
