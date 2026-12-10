from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    color_index = fields.Integer(
        string="Color Index",
        compute="_compute_color_index",
        store=True,
    )

    @api.depends("move_type", "payment_state")
    def _compute_color_index(self):
        for move in self:
            if move.move_type == "in_invoice":
                move.color_index = 10 if move.payment_state == "paid" else 1
            elif move.move_type == "out_invoice":
                move.color_index = 10 if move.payment_state == "paid" else 2
            else:
                move.color_index = 0
