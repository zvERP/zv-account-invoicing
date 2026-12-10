from lxml import etree

from odoo import fields
from odoo.tests import TransactionCase


class TestAccountInvoiceRelatedDocument(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Related Doc Partner"})
        cls.product = cls.env["product.product"].create(
            {
                "name": "Related Doc Product",
                "type": "consu",
                "invoice_policy": "order",
                "list_price": 100.0,
                "taxes_id": [(5, 0, 0)],
            }
        )

    def _create_sale_order(self):
        sale_order = self.env["sale.order"].create(
            {
                "partner_id": self.partner.id,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": self.product.id,
                            "product_uom_qty": 1.0,
                            "price_unit": 100.0,
                            "tax_id": [(5, 0, 0)],
                        },
                    )
                ],
            }
        )
        sale_order.action_confirm()
        return sale_order

    def _create_invoice(self, origin):
        return self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.partner.id,
                "invoice_date": fields.Date.today(),
                "invoice_origin": origin,
            }
        )

    def test_related_document_from_sale_order_invoice(self):
        """An invoice generated from a sale order links back to it."""
        sale_order = self._create_sale_order()
        invoice = sale_order._create_invoices()

        self.assertEqual(invoice.invoice_origin, sale_order.name)
        self.assertEqual(invoice.related_document, sale_order)

    def test_related_document_several_invoices(self):
        """The link is computed for every record, not only the last one."""
        sale_orders = self._create_sale_order() | self._create_sale_order()
        invoices = self._create_invoice(sale_orders[0].name) | self._create_invoice(
            sale_orders[1].name
        )

        values = {value["id"]: value for value in invoices.read(["related_document"])}
        for sale_order in sale_orders:
            invoice = invoices.filtered(lambda m: m.invoice_origin == sale_order.name)
            self.assertEqual(
                values[invoice.id]["related_document"],
                f"sale.order,{sale_order.id}",
            )

    def test_related_document_without_origin(self):
        """No origin, no related document."""
        invoice = self._create_invoice(False)

        self.assertFalse(invoice.related_document)

    def test_related_document_unknown_origin(self):
        """An origin which matches no document leaves the link empty."""
        invoice = self._create_invoice("S0000-UNKNOWN")

        self.assertFalse(invoice.related_document)

    def test_related_document_in_move_form_view(self):
        """The field is displayed in the account move form, after the date."""
        view = self.env["account.move"].get_view(
            view_id=self.env.ref("account.view_move_form").id,
            view_type="form",
        )
        arch = etree.fromstring(view["arch"])
        nodes = arch.xpath("//field[@name='related_document']")

        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0].get("widget"), "reference")
        self.assertEqual(nodes[0].get("invisible"), "not invoice_origin")
        self.assertEqual(
            nodes[0].getprevious().get("name"),
            "invoice_date",
        )

    def test_related_document_field_description(self):
        """The web client gets the list of models allowed in the field."""
        description = self.env["account.move"].fields_get(["related_document"])[
            "related_document"
        ]

        self.assertEqual(description["type"], "reference")
        self.assertEqual(
            [value for value, _label in description["selection"]],
            ["sale.order", "purchase.order", "contract.contract"],
        )
