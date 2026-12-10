# Rectificativas negativas

Odoo prints the amounts of a credit note (nota de crédito / rectificativa) as
positive numbers, so the printed document does not show that it is a refund.
This module adds a minus sign in front of every amount of a credit note
(`out_refund`) and of a vendor credit note (`in_refund`) in the invoice PDF and
HTML report:

- the amount of each invoice line,
- the untaxed amount of the tax totals summary,
- the amount of each tax group of the tax totals summary,
- the total of the tax totals summary.

Regular invoices and vendor bills are not affected. `account` is the only
dependency.

## Odoo 18 notes

The module is a set of report template inheritances, no Python code.

In Odoo 18 the tax totals of the invoices are rendered by
`account.document_tax_totals_template`, and the 16.0 `account.tax_groups_totals`
template no longer exists. The tax group amounts are now rows of that same
template (`tr.o_taxes`), so the three inheritances are:

| Amount | Inherited template | Xpath |
| --- | --- | --- |
| Invoice line | `account.report_invoice_document` | `//td[hasclass('o_price_total')]/span` |
| Untaxed amount | `account.document_tax_totals` | `//tr[hasclass('o_subtotal')]/td[hasclass('text-end')]/span` |
| Tax group | `account.document_tax_totals` | `//tr[hasclass('o_taxes')]//td[hasclass('o_price_total')]/span` |
| Total | `account.document_tax_totals` | `//tr[hasclass('o_total')]/td[hasclass('text-end')]/strong` |

In 16.0 the module inherited `account.tax_groups_totals` and *replaced* the
whole template with a copy that included the minus sign. That is no longer
needed: the amount of each tax group is a node of the 18.0 template, so it is
extended with an xpath like the other amounts. Note that the total of the tax
totals summary is now a `<strong>` element (it was a `<span>` in 16.0).

Odoo 18 also renders a company-currency tax summary
(`account.document_tax_totals_company_currency_template`) for invoices in a
foreign currency. As in 16.0, the module does not add signs there.

The module has no tests in 16.0; `tests/test_rectificativa_negativo.py` renders
the invoice report of an invoice, a credit note and a vendor credit note and
checks that the minus sign only shows up for the credit notes, in the four
places listed above.
