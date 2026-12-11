/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ActionMenus } from "@web/search/action_menus/action_menus";

patch(ActionMenus.prototype, "account_invoice_report_negative", {
    async setActionItems(props) {
        // Call _super before awaiting: Odoo restores it after this invocation.
        const actionItems = this._super(...arguments);
        this.canPrintNegativeInvoice = false;
        if (
            props.resModel === "account.move" &&
            (props.items.print || []).some((action) => action.negative_invoice_report)
        ) {
            this.canPrintNegativeInvoice = await this.orm.call(
                "account.move",
                "can_print_negative_invoice",
                [props.getActiveIds()],
                {
                    domain: props.isDomainSelected ? props.domain || [] : null,
                    context: props.context,
                }
            );
        }
        return actionItems;
    },

    get printItems() {
        return this._super().filter(
            ({ action }) => !action.negative_invoice_report || this.canPrintNegativeInvoice
        );
    },
});
