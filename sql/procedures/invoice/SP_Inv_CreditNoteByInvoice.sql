-- Regenerado tipado desde de329bd:app/modules/invoice/queries/credit_note_by_invoice.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_CreditNoteByInvoice
    @p1 int = NULL,
    @p2 VARCHAR(20) = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT N.IdNotaCredito,N.IdFacturaCliente,N.Prefijo,N.NumeroNotaCredito,N.NumeroAutorizacion,N.Fecha
    FROM dbo.NotaCredito AS N WITH (NOLOCK)
    WHERE N.IdFacturaCliente = @p1;
END;
