from odoo.tests import TransactionCase


class TestPartnerAccountAutonumber(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner_model = cls.env["res.partner"]
        cls.account_model = cls.env["account.account"]

    def test_new_partner_gets_receivable_and_payable_accounts(self):
        """A new contact receives its own receivable and payable accounts."""
        partner = self.partner_model.create({"name": "Autonumber Customer"})

        receivable = partner.property_account_receivable_id
        payable = partner.property_account_payable_id

        self.assertTrue(receivable, "A receivable account should be assigned")
        self.assertTrue(payable, "A payable account should be assigned")
        self.assertEqual(receivable.name, "Autonumber Customer")
        self.assertEqual(payable.name, "Autonumber Customer")
        self.assertTrue(receivable.reconcile)
        self.assertTrue(payable.reconcile)
        self.assertTrue(receivable.code.startswith("430000"))
        self.assertTrue(payable.code.startswith("400000"))

    def test_accounts_are_numbered_sequentially(self):
        """Each new contact gets the next account number of its series."""
        first = self.partner_model.create({"name": "Autonumber One"})
        second = self.partner_model.create({"name": "Autonumber Two"})

        self.assertEqual(
            int(second.property_account_receivable_id.code),
            int(first.property_account_receivable_id.code) + 1,
        )
        self.assertEqual(
            int(second.property_account_payable_id.code),
            int(first.property_account_payable_id.code) + 1,
        )

    def test_batch_create_assigns_distinct_accounts(self):
        """Creating several contacts at once creates one account per contact."""
        first, second = self.partner_model.create(
            [{"name": "Autonumber Batch A"}, {"name": "Autonumber Batch B"}]
        )

        receivable_a = first.property_account_receivable_id
        receivable_b = second.property_account_receivable_id
        self.assertNotEqual(receivable_a, receivable_b)
        self.assertEqual(receivable_a.name, "Autonumber Batch A")
        self.assertEqual(receivable_b.name, "Autonumber Batch B")
        self.assertEqual(int(receivable_b.code), int(receivable_a.code) + 1)

        payable_a = first.property_account_payable_id
        payable_b = second.property_account_payable_id
        self.assertNotEqual(payable_a, payable_b)
        self.assertEqual(int(payable_b.code), int(payable_a.code) + 1)

    def test_sequence_starts_after_six_digit_chart_codes(self):
        """A 6-digit chart account is skipped: the new pair uses 9 digits."""
        for code, name in (("430000", "Clientes"), ("400000", "Proveedores")):
            if not self.account_model.search([("code", "=", code)], limit=1):
                self.account_model.create({"code": code, "name": name})

        partner = self.partner_model.create({"name": "Autonumber Seeded"})

        receivable = partner.property_account_receivable_id
        payable = partner.property_account_payable_id
        for account, prefix in ((receivable, "430000"), (payable, "400000")):
            self.assertEqual(len(account.code), 9)
            self.assertTrue(account.code.startswith(prefix))
            self.assertTrue(int(account.code) >= int(prefix + "001"))
        self.assertEqual(
            self.account_model.search([("code", "=", "430000")], limit=1).name,
            "Clientes",
        )

    def test_partner_without_name_uses_placeholder_account_name(self):
        """A contact created without a name still gets usable accounts."""
        partner = self.partner_model.create({"type": "other"})

        self.assertEqual(partner.property_account_receivable_id.name, "Indefinido")
        self.assertEqual(partner.property_account_payable_id.name, "Indefinido")

    def test_child_contact_does_not_create_accounts(self):
        """Child contacts reuse the accounts of their parent company."""
        parent = self.partner_model.create({"name": "Autonumber Parent"})
        self.partner_model.create({"name": "Autonumber Child", "parent_id": parent.id})

        self.assertFalse(
            self.account_model.search([("name", "=", "Autonumber Child")]),
            "No account should be created for a child contact",
        )
