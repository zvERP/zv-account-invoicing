Impresión de rectificativas en negativo
============================================================

Añade al menú **Imprimir** de las rectificativas la acción **Imprimir factura
(en negativo)**, como alternativa a la impresión habitual de Odoo 18.

* Las rectificativas de cliente y proveedor se imprimen con los importes
  invertidos: precios unitarios, importes de línea, subtotales de sección,
  bases e importes de impuestos, redondeos, total, pagos y saldo pendiente.
* La opción solo aparece en el formulario de una rectificativa o cuando todos
  los documentos seleccionados en la lista son rectificativas. Se oculta en
  facturas normales, recibos y selecciones mixtas, también al seleccionar
  todos los resultados de varias páginas.
* Las cantidades y los porcentajes de descuento e impuestos no cambian.
  Una línea que ya tenga un importe negativo se imprime con importe positivo.
* Solo cambia la presentación del informe alternativo. No se modifican los
  documentos, los asientos, la impresión normal ni los totales compartidos
  con presupuestos y pedidos.
* El PDF alternativo se descarga con un nombre distinto y no se guarda como
  adjunto de la factura, para no sustituir el PDF de la impresión habitual.
* Si la compañía muestra los totales de impuestos en su propia moneda (opción
  nueva de Odoo 18), ese bloque también se imprime en negativo.

Cambios de la migración a 18.0
------------------------------

* Odoo 18 ha eliminado la plantilla ``account.tax_groups_totals``: los grupos
  de impuestos están ahora dentro de ``account.document_tax_totals_template``,
  así que el informe alternativo invierte las bases e importes de los
  impuestos directamente en ``account_invoice_report_negative.document_tax_totals_negative``
  y ya no necesita una plantilla propia de grupos de impuestos.
* Odoo 18 ya no permite elegir si los importes de línea se imprimen con
  impuestos incluidos o excluidos (los grupos
  ``account.group_show_line_subtotals_tax_included`` y
  ``account.group_show_line_subtotals_tax_excluded`` han desaparecido): la
  plantilla estándar imprime siempre ``line.price_subtotal`` y el informe
  alternativo invierte ese único importe.
* ``account.report_invoice_with_payments`` ya no llama directamente a la
  plantilla de la factura, sino a ``account.report_invoice``. El informe
  alternativo hereda esta última y activa ``print_with_payments``, con lo que
  el resultado impreso es el mismo que en 16.0.
* El menú **Imprimir** se construye ahora en
  ``ActionMenus.loadAvailablePrintItems``; el módulo oculta allí la opción
  cuando la selección no son solo rectificativas.

Instalación
-----------

Instalar ``account_invoice_report_negative``. Depende de ``account`` y ``web``;
no depende de ``rectificativa_negativo``.

Si está instalado ``rectificativa_negativo``, desinstalarlo antes de usar este
módulo: sus modificaciones globales siguen afectando a la impresión normal
mientras permanezca instalado. Este módulo no modifica ni desactiva
el antiguo automáticamente.

Uso
---

Abrir una rectificativa o seleccionar varias rectificativas en la lista de
facturas y elegir **Imprimir → Imprimir factura (en negativo)**. Las acciones
de impresión habituales siguen disponibles y mantienen su comportamiento.

El informe parte de las plantillas estándar de factura con pagos de Odoo 18,
mediante herencia primaria de QWeb. Los informes específicos que sustituyan
la plantilla de factura requieren su propia adaptación.

Pruebas
-------

Con Odoo 18 y una base de pruebas con plan contable::

    odoo-bin -d test_invoice_negative -i account_invoice_report_negative \
        --test-enable --test-tags /account_invoice_report_negative \
        --stop-after-init

Las pruebas de interfaz (Hoot) están en ``web.assets_unit_tests``, como en el
resto de Odoo 18. Se ejecutan con el resto de pruebas unitarias de ``web``, o
abriendo ``/web/tests?headless&tag=account_invoice_report_negative`` en el
navegador con un usuario administrador.
