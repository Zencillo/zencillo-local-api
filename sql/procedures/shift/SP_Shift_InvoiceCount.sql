-- Regenerado tipado desde de329bd:app/modules/shift/queries/invoice_count.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_InvoiceCount
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT COUNT(DISTINCT [IdFacturaCliente]) AS Cantidad
    FROM [dbo].[FacturaCliente] WITH (NOLOCK)
    WHERE [IdTurno] = @p1;
END;
