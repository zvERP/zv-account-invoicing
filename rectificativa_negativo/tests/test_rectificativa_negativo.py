# Copyright 2026
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import re

from odoo import Command, fields
from odoo.tests import TransactionCase, tagged

# The minus sign injected by the module, as it appears in the rendered report
# once the whitespace of the template has been removed.
SIGN = "<span>-</span>"


@tagged("post_install", "-at_install")
class TestRectificativaNegativo(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Negativo test partner"})
        cls.tax = cls.env["account.tax"].create(
            {
                "name": "Test 21%",
                "amount_type": "percent",
                "amount": 21.0,
                "type_tax_use": "sale",
            }
        )
        cls.invoice = cls._create_move("out_invoice")
        cls.refund = cls._create_move("out_refund")
        cls.in_refund = cls._create_move("in_refund")

    @classmethod
    def _create_move(cls, move_type):
        journal_type = "sale" if move_type.startswith("out_") else "purchase"
        journal = cls.env["account.journal"].search(
            [("type", "=", journal_type), ("company_id", "=", cls.env.company.id)],
            limit=1,
        )
        account = cls.env["account.account"].search(
            [
                ("account_type", "=", "income"),
                ("company_ids", "in", cls.env.company.ids),
            ],
            limit=1,
        )
        move = cls.env["account.move"].create(
            {
                "move_type": move_type,
                "partner_id": cls.partner.id,
                "journal_id": journal.id,
                "invoice_date": fields.Date.today(),
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "Migrated line",
                            "quantity": 2.0,
                            "price_unit": 100.0,
                            "tax_ids": [Command.set(cls.tax.ids)],
                            "account_id": account.id,
                        }
                    )
                ],
            }
        )
        move.action_post()
        return move

    def _render(self, move):
        """Return the HTML of the invoice report, without its whitespace."""
        html, _report_type = self.env["ir.actions.report"]._render_qweb_html(
            "account.account_invoices", move.ids
        )
        return re.sub(r"\s+", "", html.decode())

    def _assert_sign_in(self, html, opening):
        """Assert that the minus sign is rendered in the block starting with
        ``opening`` (a regular expression)."""
        block = re.search(opening, html)
        self.assertTrue(block, f"{opening} not found in the rendered report")
        self.assertIn(SIGN, block.group(0), f"missing minus sign in {opening}")

    def test_credit_note_amounts_are_negative(self):
        html = self._render(self.refund)
        # Amount of the only invoice line of the credit note
        self._assert_sign_in(html, r'<tdname="td_subtotal"[^>]*>.*?</td>')
        # Untaxed amount of the tax totals summary
        self._assert_sign_in(html, r'<trclass="o_subtotal">.*?</tr>')
        # Amount of the only tax group of the tax totals summary
        self._assert_sign_in(html, r'<trclass="o_taxes">.*?</tr>')
        # Total of the tax totals summary
        self._assert_sign_in(html, r'<trclass="o_total">.*?</tr>')
        # ...and nowhere else (one line, one subtotal, one tax group, one total)
        self.assertEqual(html.count(SIGN), 4)

    def test_invoice_amounts_are_positive(self):
        html = self._render(self.invoice)
        self.assertNotIn(SIGN, html)

    def test_vendor_credit_note_amounts_are_negative(self):
        html = self._render(self.in_refund)
        self.assertEqual(html.count(SIGN), 4)
