from lxml import etree

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestInvoiceCalendar(AccountTestInvoicingCommon):
    """Check the color index used by the invoice due dates calendar."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.action = cls.env.ref("invoice_calendar.action_all_invoices_calendar")

    def _register_full_payment(self, move):
        self.env["account.payment.register"].with_context(
            active_model="account.move",
            active_ids=move.ids,
        ).create({})._create_payments()
        self.assertEqual(move.payment_state, "paid")

    def test_customer_invoice_color_index(self):
        """Unpaid customer invoices are red, paid ones are green."""
        invoice = self._create_invoice(move_type="out_invoice", post=True)
        self.assertEqual(invoice.payment_state, "not_paid")
        self.assertEqual(invoice.color_index, 2)

        self._register_full_payment(invoice)
        self.assertEqual(invoice.color_index, 10)

    def test_vendor_bill_color_index(self):
        """Unpaid vendor bills are a different color than customer invoices."""
        bill = self._create_invoice(move_type="in_invoice", post=True)
        self.assertEqual(bill.payment_state, "not_paid")
        self.assertEqual(bill.color_index, 1)

        self._register_full_payment(bill)
        self.assertEqual(bill.color_index, 10)

    def test_other_moves_have_no_color(self):
        """Only invoices and bills are colored in the calendar."""
        refund = self._create_invoice(move_type="out_refund", post=True)
        self.assertEqual(refund.color_index, 0)

        entry = self.env["account.move"].create({
            "move_type": "entry",
            "journal_id": self.company_data["default_journal_misc"].id,
        })
        self.assertEqual(entry.color_index, 0)

    def test_calendar_action(self):
        """The action opens the calendar of the invoices and bills due dates."""
        self.assertEqual(self.action.res_model, "account.move")
        self.assertEqual(self.action.view_mode, "calendar")
        self.assertEqual(
            self.action.domain,
            "[('move_type', 'in', ['out_invoice', 'in_invoice'])]",
        )

    def test_calendar_view_is_loadable(self):
        """The calendar view is the one of the model, based on the due date."""
        views = self.env["account.move"].get_views([(False, "calendar")])
        arch = etree.fromstring(views["views"]["calendar"]["arch"])
        self.assertEqual(arch.tag, "calendar")
        self.assertEqual(arch.get("date_start"), "invoice_date_due")
        self.assertEqual(arch.get("color"), "color_index")
        self.assertEqual(arch.get("create"), "false")
        self.assertIn("color_index", views["models"]["account.move"]["fields"])
