/** @odoo-module **/

import "@account_invoice_report_negative/js/action_menus";
import { startServer } from "@bus/../tests/helpers/mock_python_environment";
import { makeTestEnv } from "@web/../tests/helpers/mock_env";
import { click, getFixture, mount, nextTick } from "@web/../tests/helpers/utils";
import { hotkeyService } from "@web/core/hotkeys/hotkey_service";
import { ormService } from "@web/core/orm_service";
import { registry } from "@web/core/registry";
import { uiService } from "@web/core/ui/ui_service";
import { ActionMenus } from "@web/search/action_menus/action_menus";
import { Component, useState, xml } from "@odoo/owl";

class MenuHarness extends Component {
    setup() {
        this.state = useState({ ...this.props });
    }
}
MenuHarness.components = { ActionMenus };
MenuHarness.template = xml`<ActionMenus t-props="state"/>`;

QUnit.module("account_invoice_report_negative", (hooks) => {
    hooks.beforeEach(async () => {
        // Wait for the shared mail/bus fixtures before the browser can close.
        await startServer();
        const services = registry.category("services");
        services.add("orm", ormService);
        services.add("action", { start: () => ({ doAction() {} }) });
        services.add("hotkey", hotkeyService);
        services.add("ui", uiService);
    });

    async function makeMenu({ ids = [1], allowed = false, ...props } = {}) {
        const calls = [];
        const env = await makeTestEnv({
            mockRPC(route, args) {
                if (args.method === "can_print_negative_invoice") {
                    calls.push(args);
                    return typeof allowed === "function" ? allowed(args) : allowed;
                }
            },
        });
        const menu = await mount(MenuHarness, getFixture(), {
            env,
            props: {
                context: {},
                getActiveIds: () => ids,
                resModel: "account.move",
                items: {
                    print: [
                        { id: 1, name: "Invoice" },
                        { id: 2, name: "Print Invoice (negative)", negative_invoice_report: true },
                    ],
                },
                ...props,
            },
        });
        await click(getFixture(), ".o_cp_action_menus .dropdown-toggle");
        return { menu, calls };
    }

    function printLabels() {
        return [...getFixture().querySelectorAll(".o_menu_item")].map((item) => item.textContent.trim());
    }

    QUnit.test("normal invoices keep only standard printing", async (assert) => {
        const { calls } = await makeMenu();
        assert.deepEqual(printLabels(), ["Invoice"]);
        assert.deepEqual(calls[0].args, [[1]]);
        assert.strictEqual(calls[0].kwargs.domain, null);
    });

    QUnit.test("credit notes offer both print options", async (assert) => {
        await makeMenu({ ids: [2, 3], allowed: true });
        assert.deepEqual(printLabels(), ["Invoice", "Print Invoice (negative)"]);
    });

    QUnit.test("mixed selections hide negative printing", async (assert) => {
        await makeMenu({ ids: [1, 2], allowed: false });
        assert.deepEqual(printLabels(), ["Invoice"]);
    });

    QUnit.test("select all checks records outside the visible page", async (assert) => {
        const domain = [["id", "in", [1, 2, 3]]];
        const { calls } = await makeMenu({ ids: [2], isDomainSelected: true, domain });
        assert.deepEqual(calls[0].kwargs.domain, domain);
        assert.deepEqual(printLabels(), ["Invoice"]);
    });

    QUnit.test("navigating between documents updates the print menu", async (assert) => {
        const { menu } = await makeMenu({
            ids: [2], allowed: (args) => args.args[0][0] === 2,
        });
        assert.deepEqual(printLabels(), ["Invoice", "Print Invoice (negative)"]);
        menu.state.getActiveIds = () => [1];
        await nextTick();
        assert.deepEqual(printLabels(), ["Invoice"]);
        menu.state.getActiveIds = () => [2];
        await nextTick();
        assert.deepEqual(printLabels(), ["Invoice", "Print Invoice (negative)"]);
    });

    QUnit.test("other models do not request credit note availability", async (assert) => {
        const { calls } = await makeMenu({
            resModel: "res.partner", items: { print: [{ id: 1, name: "Partner report" }] },
        });
        assert.deepEqual(calls, []);
        assert.deepEqual(printLabels(), ["Partner report"]);
    });
});
