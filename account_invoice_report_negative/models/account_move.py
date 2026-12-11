from odoo import api, models
from odoo.osv import expression


class AccountMove(models.Model):
    _inherit = "account.move"

    @api.model
    def get_views(self, views, options=None):
        result = super().get_views(views, options=options)
        report = self.env.ref(
            "account_invoice_report_negative.action_report_invoice_negative",
            raise_if_not_found=False,
        )
        if report:
            for view in result["views"].values():
                for action in view.get("toolbar", {}).get("print", []):
                    if action["id"] == report.id:
                        action["negative_invoice_report"] = True
        return result

    @api.model
    def can_print_negative_invoice(self, move_ids, domain=None):
        """Check the actual selection, including records on other list pages."""
        if domain is None:
            if not move_ids:
                return False
            domain = [("id", "in", move_ids)]
        non_refunds = expression.AND([
            domain, [("move_type", "not in", ("out_refund", "in_refund"))],
        ])
        return bool(self.search_count(domain, limit=1)) and not self.search_count(
            non_refunds, limit=1
        )
