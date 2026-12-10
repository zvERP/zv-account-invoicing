# Partner Account Autonumber

Assigns a sequential accounting code to every new company contact, so each
customer and each supplier has its own receivable and payable account instead of
sharing the generic ones of the chart of accounts.

## Behaviour

When a contact **without a parent** is created:

- a receivable account is created with the next free code of the `430000`
  series (`430000001`, `430000002`, ...),
- a payable account is created with the next free code of the `400000`
  series (`400000001`, `400000002`, ...),
- both accounts take the contact name and are marked as reconcilable,
- they are stored on the contact as `property_account_receivable_id` and
  `property_account_payable_id`.

Contacts created with a `parent_id` (child contacts) do not get their own
accounts; they keep using the accounts of their parent company. A contact
created without a name gets accounts named `Indefinido`.

The next code is found by looking for the last existing account whose code
starts with the series prefix, so the sequence continues from whatever is
already in the database and can be seeded with a chart of accounts that already
uses 6-digit codes (those are skipped and the 9-digit series starts at
`430000001` / `400000001`).

## Odoo 18 notes

- `res.partner.create` is overridden with `@api.model_create_multi` and loops
  over `vals_list`, as requested by the ORM since 17.0. Creating several
  contacts in one call gives each of them its own pair of accounts.
- `account.account.code` has been a computed (inversed, company dependent)
  field over `code_store` since 17.0. It can still be written in `create()` and
  used in `search(order=..., domain=...)`, so the numbering logic is unchanged.
