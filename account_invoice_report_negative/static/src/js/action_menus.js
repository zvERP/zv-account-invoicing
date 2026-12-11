import { patch } from "@web/core/utils/patch";
import { ActionMenus } from "@web/search/action_menus/action_menus";

patch(ActionMenus.prototype, {
    async loadAvailablePrintItems() {
        // Load the standard print options first: the credit note check needs an
        // RPC round-trip, and the print menu is only built when it opens.
        const printItems = await super.loadAvailablePrintItems();
        this.canPrintNegativeInvoice = false;
        if (
            this.props.resModel === "account.move" &&
            (this.props.items.print || []).some((action) => action.negative_invoice_report)
        ) {
            this.canPrintNegativeInvoice = await this.orm.call(
                "account.move",
                "can_print_negative_invoice",
                [this.props.getActiveIds()],
                {
                    domain: this.props.isDomainSelected ? this.props.domain || [] : null,
                    context: this.props.context,
                }
            );
        }
        return printItems.filter(
            ({ action }) => !action.negative_invoice_report || this.canPrintNegativeInvoice
        );
    },
});
