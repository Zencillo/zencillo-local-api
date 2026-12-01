-- Regenerado tipado desde de329bd:app/modules/invoice/queries/credit_notes.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_CreditNotes
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT NC.IdNotaCredito, NC.IdFacturaCliente, NC.Prefijo,
           NC.NumeroNotaCredito, NC.NumeroAutorizacion, NC.Fecha
    FROM dbo.NotaCredito NC WITH (NOLOCK);
END;
