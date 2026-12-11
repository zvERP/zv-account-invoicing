import { beforeEach, describe, expect, test } from "@odoo/hoot";
import { queryAllTexts } from "@odoo/hoot-dom";
import { mailModels } from "@mail/../tests/mail_test_helpers";
import {
    contains,
    defineModels,
    fields,
    models,
    mountView,
    onRpc,
} from "@web/../tests/web_test_helpers";

class AccountMove extends models.Model {
    _name = "account.move";

    name = fields.Char();

    _records = [
        { id: 1, name: "INV/2026/0001" },
        { id: 2, name: "RINV/2026/0001" },
        { id: 3, name: "RINV/2026/0002" },
    ];
}

class Foo extends models.Model {
    _name = "foo";

    name = fields.Char();

    _records = [{ id: 1, name: "Foo" }];
}

defineModels({ ...mailModels, AccountMove, Foo });

describe.current.tags("desktop", "account_invoice_report_negative");

const printItems = [
    { id: 1, name: "Invoice" },
    { id: 2, name: "Print Invoice (negative)", negative_invoice_report: true },
];

beforeEach(() => {
    onRpc("has_group", () => true);
});

/** Mock `can_print_negative_invoice` and collect the calls it receives. */
function mockCanPrintNegativeInvoice(handler) {
    const calls = [];
    onRpc("account.move", "can_print_negative_invoice", (params) => {
        calls.push(params);
        return typeof handler === "function" ? handler(params) : handler;
    });
    return calls;
}

async function mountList({ resModel = "account.move", items = printItems, limit } = {}) {
    const limitAttribute = limit ? ` limit="${limit}"` : "";
    await mountView({
        type: "list",
        resModel,
        arch: /* xml */ `<list${limitAttribute}><field name="name"/></list>`,
        actionMenus: { action: [], print: items },
    });
}

const PRINT_TOGGLE = ".o_list_selection_container .o_cp_action_menus .dropdown-toggle:eq(0)";

/**
 * Open the print menu of the selected records. The print items of the action
 * menu are only loaded when the menu is opened.
 */
async function openPrintMenu(expectedCount) {
    await contains(PRINT_TOGGLE).click();
    expect(".o-dropdown--menu .o_menu_item").toHaveCount(expectedCount);
    return queryAllTexts(".o-dropdown--menu .o_menu_item");
}

async function selectRows(...indexes) {
    for (const index of indexes) {
        await contains(`.o_data_row:eq(${index}) .o_list_record_selector input`).click();
    }
}

test("normal invoices keep only the standard print option", async () => {
    const calls = mockCanPrintNegativeInvoice(false);
    await mountList();
    await selectRows(0);
    expect(await openPrintMenu(1)).toEqual(["Invoice"]);
    expect(calls.length).toBe(1);
    expect(calls[0].args).toEqual([[1]]);
    expect(calls[0].kwargs.domain).toBe(null);
});

test("credit notes offer both print options", async () => {
    mockCanPrintNegativeInvoice(({ args: [ids] }) => ids.every((id) => id !== 1));
    await mountList();
    await selectRows(1, 2);
    expect(await openPrintMenu(2)).toEqual(["Invoice", "Print Invoice (negative)"]);
});

test("mixed selections hide the negative print option", async () => {
    mockCanPrintNegativeInvoice(false);
    await mountList();
    await selectRows(0, 1);
    expect(await openPrintMenu(1)).toEqual(["Invoice"]);
});

test("select all sends the searched domain instead of the visible page", async () => {
    const calls = mockCanPrintNegativeInvoice(false);
    await mountList({ limit: 2 });
    await contains("thead .o_list_record_selector input").click();
    await contains(".o_list_selection_box .o_list_select_domain").click();
    expect(await openPrintMenu(1)).toEqual(["Invoice"]);
    expect(calls.length).toBe(1);
    expect(calls[0].kwargs.domain).toEqual([]);
});

test("the print menu is checked again every time it opens", async () => {
    const calls = mockCanPrintNegativeInvoice(false);
    await mountList();
    await selectRows(0);
    expect(await openPrintMenu(1)).toEqual(["Invoice"]);
    // closing the menu, then opening it again asks for the availability again.
    await contains(PRINT_TOGGLE).click();
    expect(await openPrintMenu(1)).toEqual(["Invoice"]);
    expect(calls.length).toBe(2);
});

test("other models never ask for credit note availability", async () => {
    const calls = mockCanPrintNegativeInvoice(true);
    await mountList({ resModel: "foo", items: [{ id: 1, name: "Partner report" }] });
    await selectRows(0);
    expect(await openPrintMenu(1)).toEqual(["Partner report"]);
    expect(calls).toEqual([]);
});
