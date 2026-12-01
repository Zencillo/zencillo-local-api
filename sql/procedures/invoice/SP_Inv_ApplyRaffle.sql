-- Regenerado tipado desde de329bd:app/modules/invoice/queries/apply_raffle.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_ApplyRaffle
    @p1 int = NULL,
    @p2 VARCHAR(20) = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.FacturaCliente SET AplicaSorteo = 1
    WHERE IdFacturaCliente = @p1;
END;
