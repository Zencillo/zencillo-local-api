-- Regenerado tipado desde de329bd:app/modules/license/queries/printing_sale_points.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_PrintingSalePoints
    @p1 int = NULL,
    @p2 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT IdCompania, IdCentroVenta, IdPuntoVenta, Documento, Posicion, PosicionFinal
    FROM dbo.PuntoVentaImpresion
    WHERE Documento = '1' AND IdCompania = @p1 AND IdCentroVenta = @p2;
END;
