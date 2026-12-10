# Intereses de demora en facturas

Calcula los intereses de demora de las facturas de cliente vencidas conforme a
la Ley 3/2004 (medidas de lucha contra la morosidad) y genera el escrito de
reclamación en PDF.

## Configuración

**Facturación > Intereses de demora** (solo administradores de contabilidad).
Hay una configuración por compañía con:

- **Etiquetas de contacto** a las que se aplica (solo se calculan intereses en
  facturas de contactos con alguna de esas etiquetas).
- **Tipo de interés nominal anual** (por defecto 10,40 %, tipo legal del
  art. 7 de la Ley 3/2004).
- **Gastos de cobro por factura** (indemnización fija del art. 8, 40 € por
  defecto).
- Datos del reclamante que se imprimen en el escrito: representante, DNI,
  acreditación de la representación, domicilio a efectos de notificaciones y
  lugar de firma. El domicilio y el lugar de firma se proponen a partir de la
  dirección de la compañía.

El encabezado del escrito (destinatario) se configura por contacto en la
pestaña **Facturación** del contacto, campo *Encabezado de reclamación de
intereses*; si se deja vacío se usa «AL EXCMO. » seguido del nombre del
cliente.

## Cálculo

En la factura aparece la pestaña **Intereses de demora** con el vencimiento
legal, los días de demora, la base, los intereses, la indemnización y el total
a reclamar, junto con la liquidación por tramos. El cálculo:

- Se aplica solo a facturas de cliente publicadas de contactos etiquetados.
- Toma como base el total de la factura, IVA incluido.
- Usa como vencimiento el pactado en la factura, 30 días si no consta, con un
  máximo de 60 días desde la fecha de factura (art. 4 de la Ley 3/2004), salvo
  que se indique un *vencimiento a efectos de demora* manual.
- Devenga interés simple (base × tipo / 100 × días / 365) desde el día
  siguiente al vencimiento, abriendo un tramo por cada cobro o compensación
  conciliado con la factura, y hasta la fecha de cobro completo o, si sigue
  pendiente, hasta la fecha de cálculo.

## Escrito de reclamación

**Imprimir > Reclamación de intereses de demora** en la factura. Las fechas de
presentación (FACe) y de aprobación de la conformidad, que solo se usan en el
escrito, se rellenan en la misma pestaña. Si la factura no ha devengado
intereses el informe se rechaza con un error.

## Notas sobre Odoo 18.0

La lógica de negocio no cambió en la migración: Odoo 18 no incorpora ningún
cálculo de intereses de demora, por lo que no se ha podido eliminar código
redundante. Los cambios han sido de API:

- El informe QWeb usa `t-out` en lugar de `t-esc` (directiva obsoleta en 18).
- Los mensajes traducidos usan `self.env._()` en lugar de `odoo._`.
- Las expresiones `attrs`/`states` de las vistas se han convertido a
  `invisible` (hecho por la herramienta de pre-migración y revisado).
