from copy import deepcopy

from lxml import etree

from odoo import Command
from odoo.tests import tagged
from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestInvoiceReportNegative(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner_a.lang = "en_US"
        cls.tax_sale_a.amount = 21
        cls.tax_purchase_a.amount = 21
        cls.env.user.write({
            "groups_id": [
                Command.unlink(cls.env.ref("account.group_show_line_subtotals_tax_included").id),
                Command.link(cls.env.ref("account.group_show_line_subtotals_tax_excluded").id),
            ],
        })
        cls.negative_report = cls.env.ref(
            "account_invoice_report_negative.action_report_invoice_negative"
        )

    def _invoice(self, move_type="out_refund", amounts=None, post=False):
        tax = self.tax_sale_a if move_type.startswith("out_") else self.tax_purchase_a
        return self.init_invoice(
            move_type,
            invoice_date="2026-01-15",
            amounts=[100.0] if amounts is None else amounts,
            taxes=tax,
            post=post,
        )

    def _render(self, invoices, report=None):
        html, _ = self.env["ir.actions.report"]._render_qweb_html(
            (report or self.negative_report).report_name, invoices.ids
        )
        return etree.HTML(html)

    def _assert_amounts(self, document, xpath, expected, currency):
        nodes = document.xpath(xpath)
        amounts = [
            float(
                "".join(node.itertext())
                .replace(currency.symbol, "")
                .replace("\xa0", "")
                .replace("\ufeff", "")
                .replace(" ", "")
                .replace(",", "")
                .strip()
            )
            for node in nodes
        ]
        self.assertEqual(amounts, [currency.round(value) for value in expected], xpath)

    def test_action_is_an_additional_print_option(self):
        standard = self.env.ref("account.account_invoices")
        self.assertEqual(self.negative_report.binding_model_id.model, "account.move")
        self.assertEqual(self.negative_report.binding_type, "report")
        self.assertEqual(self.negative_report.report_type, "qweb-pdf")
        self.assertNotEqual(self.negative_report.report_name, standard.report_name)
        self.assertFalse(self.negative_report.attachment)
        self.assertFalse(self.negative_report.attachment_use)
        reports = self.env["ir.actions.actions"].get_bindings("account.move")["report"]
        self.assertIn(standard.id, [report["id"] for report in reports])
        self.assertIn(self.negative_report.id, [report["id"] for report in reports])

    def test_spanish_action_label(self):
        self.env["res.lang"].sudo()._activate_lang("es_ES")
        self.env["ir.module.module"].sudo().search([
            ("name", "=", "account_invoice_report_negative"),
        ])._update_translations(filter_lang="es_ES")
        self.assertEqual(
            self.negative_report.with_context(lang="es_ES").name,
            "Imprimir factura (en negativo)",
        )

    def test_only_negative_report_has_conditional_visibility(self):
        views = self.env["account.move"].get_views([
            (self.env.ref("account.view_move_form").id, "form"),
            (self.env.ref("account.view_invoice_tree").id, "list"),
        ], options={"toolbar": True})["views"]
        standard = self.env.ref("account.account_invoices")
        for view in views.values():
            reports = {action["id"]: action for action in view["toolbar"]["print"]}
            self.assertTrue(reports[self.negative_report.id]["negative_invoice_report"])
            self.assertNotIn("negative_invoice_report", reports[standard.id])
        # Decorating a loaded view must not modify cached action bindings.
        bindings = self.env["ir.actions.actions"].get_bindings("account.move")
        self.assertTrue(all("negative_invoice_report" not in action for action in bindings["report"]))

    def test_print_option_requires_only_credit_notes(self):
        moves = self.env["account.move"]
        refunds = self._invoice("out_refund") | self._invoice("in_refund")
        self.assertFalse(moves.can_print_negative_invoice([]))
        self.assertTrue(moves.can_print_negative_invoice(refunds.ids))
        for refund in refunds:
            self.assertTrue(moves.can_print_negative_invoice(refund.ids))
        for move_type in ("out_invoice", "in_invoice", "out_receipt", "in_receipt"):
            invoice = self._invoice(move_type)
            self.assertFalse(moves.can_print_negative_invoice(invoice.ids))
            self.assertFalse(moves.can_print_negative_invoice((refunds | invoice).ids))
            self.assertFalse(
                moves.with_context(default_move_type="out_refund").can_print_negative_invoice(invoice.ids)
            )

    def test_select_all_checks_the_entire_domain(self):
        moves = self.env["account.move"]
        refunds = self._invoice("out_refund") | self._invoice("in_refund")
        invoice = self._invoice("out_invoice")
        self.assertTrue(moves.can_print_negative_invoice(
            refunds[:1].ids, domain=[("id", "in", refunds.ids)],
        ))
        self.assertFalse(moves.can_print_negative_invoice(
            refunds[:1].ids, domain=[("id", "in", (refunds | invoice).ids)],
        ))
        self.assertFalse(moves.can_print_negative_invoice(
            refunds.ids, domain=[("id", "=", 0)],
        ))

    def test_customer_and_vendor_credit_notes(self):
        for move_type in ("out_refund", "in_refund"):
            with self.subTest(move_type=move_type):
                refund = self._invoice(move_type)
                original_amounts = refund.read(["amount_total", "tax_totals"])
                original_lines = refund.line_ids.read(["debit", "credit", "price_unit"])
                for report, sign in ((self.env.ref("account.account_invoices"), 1),
                                     (self.negative_report, -1)):
                    document = self._render(refund, report)
                    self._assert_amounts(
                        document, "//table[@name='invoice_line_table']//td[contains(@class, 'o_price_total')]",
                        [sign * 100], refund.currency_id,
                    )
                    self._assert_amounts(
                        document, "//tr[contains(@class, 'o_subtotal')]/td[last()]",
                        [sign * 100], refund.currency_id,
                    )
                    self._assert_amounts(
                        document, "//div[@id='total']//td[contains(@class, 'o_price_total')]",
                        [sign * 21], refund.currency_id,
                    )
                    self._assert_amounts(
                        document, "//tr[contains(@class, 'o_total')]/td[last()]",
                        [sign * 121], refund.currency_id,
                    )
                # Printing the alternative must not affect later standard prints.
                standard = self._render(refund, self.env.ref("account.account_invoices"))
                self._assert_amounts(
                    standard, "//tr[contains(@class, 'o_total')]/td[last()]",
                    [121], refund.currency_id,
                )
                self.assertEqual(refund.read(["amount_total", "tax_totals"]), original_amounts)
                self.assertEqual(refund.line_ids.read(["debit", "credit", "price_unit"]), original_lines)

    def test_invoices_and_receipts_keep_the_standard_document(self):
        for move_type in ("out_invoice", "in_invoice", "out_receipt", "in_receipt"):
            with self.subTest(move_type=move_type):
                invoice = self._invoice(move_type)
                standard = self._render(invoice, self.env.ref("account.account_invoices"))
                alternative = self._render(invoice)
                self.assertTrue(standard.xpath("//div[@class='page']"))
                self.assertEqual(
                    [etree.tostring(page) for page in standard.xpath("//div[@class='page']")],
                    [etree.tostring(page) for page in alternative.xpath("//div[@class='page']")],
                )

    def test_mixed_batch_only_inverts_credit_notes(self):
        invoices = self.env["account.move"]
        for move_type in ("out_refund", "out_invoice", "in_refund", "in_invoice"):
            invoices |= self._invoice(move_type)
        self._assert_amounts(
            self._render(invoices), "//tr[contains(@class, 'o_total')]/td[last()]",
            [-121, 121, -121, 121], invoices[0].currency_id,
        )

    def test_negative_and_zero_lines_and_section_subtotals(self):
        refund = self._invoice(amounts=[100.0, -20.0, 0.0])
        refund.invoice_line_ids.sequence = 20
        refund.write({"invoice_line_ids": [Command.create({
            "display_type": "line_section", "name": "Section", "sequence": 1,
        })]})
        document = self._render(refund)
        self._assert_amounts(
            document, "//table[@name='invoice_line_table']//td[contains(@class, 'o_price_total')]",
            [-100, 20, 0], refund.currency_id,
        )
        self._assert_amounts(
            document, "//table[@name='invoice_line_table']//tr[td[@name='account_invoice_line_name']]/td[3]/span",
            [-100, 20, 0], refund.currency_id,
        )
        self._assert_amounts(
            document, "//tr[contains(@class, 'is-subtotal')]/td/span",
            [-80], refund.currency_id,
        )
        self._assert_amounts(
            document, "//tr[contains(@class, 'o_total')]/td[last()]",
            [-96.8], refund.currency_id,
        )
        self.assertNotIn("--", "".join(document.itertext()))
        self.assertNotIn("-0.00", "".join(document.itertext()))

    def test_tax_included_line_totals(self):
        settings = self.env["res.config.settings"].create({})
        settings.show_line_subtotals_tax_selection = "tax_included"
        settings.flush_recordset()
        settings.execute()
        self.assertTrue(self.env.user.has_group("account.group_show_line_subtotals_tax_included"))
        self.assertFalse(self.env.user.has_group("account.group_show_line_subtotals_tax_excluded"))
        refund = self._invoice()
        self._assert_amounts(
            self._render(refund, self.env.ref("account.account_invoices")),
            "//table[@name='invoice_line_table']//td[contains(@class, 'o_price_total')]",
            [121], refund.currency_id,
        )
        self._assert_amounts(
            self._render(refund), "//table[@name='invoice_line_table']//td[contains(@class, 'o_price_total')]",
            [-121], refund.currency_id,
        )

    def test_tax_bases_and_withholding(self):
        refund = self._invoice()
        withholding = self.tax_sale_a.copy({
            "name": "Withholding", "amount": -5,
            "tax_group_id": self.env["account.tax.group"].create({"name": "Withholding"}).id,
        })
        refund.invoice_line_ids.tax_ids |= withholding
        document = self._render(refund)
        self._assert_amounts(
            document, "//div[@id='total']//td[contains(@class, 'o_price_total')]",
            [-21, 5], refund.currency_id,
        )
        bases = document.xpath("//div[@id='total']//td[1]/span[@class='text-nowrap']/span[@class='oe_currency_value']")
        self.assertEqual([float(base.text.replace("\ufeff", "")) for base in bases], [-100, -100])

    def test_cash_rounding(self):
        refund = self._invoice(amounts=[100.01])
        refund.invoice_cash_rounding_id = self.cash_rounding_a
        self.assertIn("amount_total_rounded", refund.tax_totals)
        document = self._render(refund)
        self._assert_amounts(
            document, "//tr[contains(@class, 'o_total')]/td[last()]",
            [-refund.tax_totals["amount_total_rounded"]], refund.currency_id,
        )
        self._assert_amounts(
            document, "//div[@id='total']//td[normalize-space(.)='Rounding']/following-sibling::td[1]",
            [-refund.tax_totals["rounding_amount"]], refund.currency_id,
        )

    def test_partial_refund_payment_and_residual(self):
        refund = self._invoice(post=True)
        self.env["account.payment.register"].with_context(
            active_model="account.move", active_ids=refund.ids,
        ).create({"amount": 40.0, "payment_date": refund.date})._create_payments()
        self.assertEqual(refund.amount_residual, 81)
        document = self._render(refund)
        self._assert_amounts(
            document, "//tr[td/i[contains(@class, 'oe_payment_label')]]/td[last()]",
            [-40], refund.currency_id,
        )
        self._assert_amounts(
            document, "//tr[td[normalize-space(.)='Amount Due']]/td[last()]",
            [-81], refund.currency_id,
        )

    def test_shared_tax_templates_are_unchanged(self):
        refund = self._invoice()
        tax_totals = deepcopy(refund.tax_totals)
        # SO/PO also call this template, without an account.move in the context.
        standard = self.env["ir.qweb"]._render(
            "account.document_tax_totals", {"tax_totals": tax_totals}
        )
        self._render(refund)
        self.assertEqual(
            standard,
            self.env["ir.qweb"]._render("account.document_tax_totals", {"tax_totals": tax_totals}),
        )
        self.assertEqual(tax_totals, refund.tax_totals)
        document = etree.HTML(str(standard))
        self._assert_amounts(
            document, "//tr[contains(@class, 'o_total')]/td[last()]",
            [121], refund.currency_id,
        )
