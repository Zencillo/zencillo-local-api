-- Regenerado tipado desde de329bd:app/modules/invoice/queries/raffle_state.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_RaffleState
    @p1 int = NULL,
    @p2 VARCHAR(20) = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CONVERT(INT, F.AplicaSorteo) AS AplicaSorteo FROM dbo.FacturaCliente AS F
    WHERE F.IdFacturaCliente = @p1;
END;
