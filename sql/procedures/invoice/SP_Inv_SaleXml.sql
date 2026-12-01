-- Regenerado tipado desde de329bd:app/modules/invoice/queries/sale_xml.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_SaleXml
    @p1 varchar(8000) = NULL,
    @p2 varchar(8000) = NULL,
    @p3 varchar(8000) = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 int = NULL,
    @p8 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE P SET XMLFacturacion = @p1, XMLFidelizacion = @p2, XMLConsolidacion = @p3,
        IdFactura = COALESCE(CAST(@p4 AS int), IdFactura)
    FROM dbo.ControlProcesosPorVenta AS P
    WHERE P.IdVenta = @p5;
END;
