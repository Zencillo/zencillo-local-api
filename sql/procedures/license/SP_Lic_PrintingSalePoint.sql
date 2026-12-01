-- Regenerado tipado desde de329bd:app/modules/license/queries/printing_sale_point.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_PrintingSalePoint
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT IdCompania, IdCentroVenta, IdPuntoVenta, Documento, Posicion, PosicionFinal
      FROM PuntoVentaImpresion
      WHERE Documento = '1' AND IdPuntoVenta = @p1;
END;
