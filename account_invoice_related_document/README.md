# Account Invoice Related Document Link

Adds a read-only `Related Document` reference field on journal entries and
invoices that links back to the document which created them (the origin).

The link is computed from the `Origin` field (`invoice_origin`) of the
account move: the module looks for a sale order with the same name and, when
the corresponding module is installed, for a purchase order or a contract.
Nothing is stored, so the field always reflects the current origin.

* Sale orders (`sale.order`) are always available, `sale` is a dependency.
* Purchase orders (`purchase.order`) are only looked up when the `purchase`
  module is installed.
* Contracts (`contract.contract`) are only looked up when the
  `contract` module is installed.

In Odoo 18 the field is computed for every record of the recordset; in 16.0
only the last record of a batch got its value, which was invisible in the
form view but wrong for any multi-record read.

The field is displayed in the account move form, right after the invoice
date, and is only visible when the move has an origin.
