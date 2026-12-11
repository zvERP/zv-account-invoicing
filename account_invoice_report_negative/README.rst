Impresión de rectificativas en negativo
============================================================

Añade al menú **Imprimir** de las rectificativas la acción **Imprimir factura
(en negativo)**, como alternativa a la impresión habitual de Odoo 16.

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

Instalación
-----------

Instalar ``account_invoice_report_negative``. Depende de ``account`` y ``web``;
no depende de ``rectificativa_negativo``.

Si está instalado ``rectificativa_negativo``, desinstalarlo antes de usar este
módulo: sus modificaciones globales siguen afectando a la impresión normal
mientras permanezca instalado. Este módulo nuevo no modifica ni desactiva
el antiguo automáticamente.

Uso
---

Abrir una rectificativa o seleccionar varias rectificativas en la lista de
facturas y elegir **Imprimir → Imprimir factura (en negativo)**. Las acciones
de impresión habituales siguen disponibles y mantienen su comportamiento.

El informe parte de las plantillas estándar de factura con pagos de Odoo 16,
mediante herencia primaria de QWeb. Los informes específicos que sustituyan
la plantilla de factura requieren su propia adaptación.

Pruebas
-------

Con Odoo 16 y una base de pruebas con plan contable::

    odoo-bin -d test_invoice_negative -i account_invoice_report_negative \
        --test-enable --test-tags /account_invoice_report_negative \
        --stop-after-init
