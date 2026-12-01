-- Regenerado tipado desde de329bd:app/modules/invoice/queries/insert_credit_note.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_InsertCreditNote
    @p1 varchar(15) = NULL,
    @p2 varchar(50) = NULL,
    @p3 varchar(49) = NULL,
    @p4 datetime = NULL,
    @p5 int = NULL,
    @p6 VARCHAR(20) = NULL,
    @p7 int = NULL,
    @p8 int = NULL,
    @p9 int = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT dbo.NotaCredito (IdFacturaCliente,Prefijo,NumeroNotaCredito,NumeroAutorizacion,Fecha)
    VALUES (@p5, @p1, @p2, @p3, CONVERT(datetime, @p4, 120));
END;
