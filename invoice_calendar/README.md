# Account Invoice Calendar

Shows the due dates of customer invoices and vendor bills in a calendar view
(*Invoicing > Invoice calendar*), so the accountant sees at a glance what is
due and what is already paid.

The calendar uses `invoice_date_due` as its start date and the `color_index`
field of `account.move` as its color:

| Move                      | Color index |
| ------------------------- | ----------- |
| Vendor bill, unpaid       | 1           |
| Customer invoice, unpaid  | 2           |
| Invoice or bill, paid     | 10          |
| Any other journal entry   | 0           |

Only invoices and bills (`out_invoice`, `in_invoice`) are shown, and events
cannot be created from the calendar.

## Odoo 18 notes

The module needed no functional change to run on 18.0: the calendar view API
(`date_start`, `color`, `mode`, `create`) and the `account.move` fields used by
the view (`invoice_date_due`, `amount_residual`, `payment_state`) are the same
as in 16.0.

The one fix is that `color_index` now declares its dependencies
(`move_type`, `payment_state`). In 16.0 the stored field was computed without
`@api.depends`, so it was only computed when the entry was created and an
invoice that was paid afterwards kept its "unpaid" color. The color now follows
the payment status, which is what the module is meant to show.

## Tests

`tests/test_invoice_calendar.py` posts a customer invoice and a vendor bill,
registers their payment and checks `color_index`, checks that other journal
entries are not colored, and loads the calendar view of `account.move` to make
sure it still matches the 18.0 calendar API.
