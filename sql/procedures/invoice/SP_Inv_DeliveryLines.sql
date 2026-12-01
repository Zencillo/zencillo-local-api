-- Regenerado tipado desde de329bd:app/modules/invoice/queries/delivery_lines.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_DeliveryLines
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT D.IdActaEntregaDetalle, D.IdActaEntrega, D.Premio, D.Cantidad, D.TotalPuntos, D.TotalValorEmpresa
    FROM dbo.ActaEntregaDetalle AS D WHERE D.IdActaEntrega = @p1;
END;
