-- Regenerado tipado desde de329bd:app/modules/invoice/queries/cashback_by_shift.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_CashbackByShift
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CBT.*
    FROM dbo.CashBackTurno CBT WITH (NOLOCK)
    WHERE CBT.IdTurno = @p1
    ORDER BY CBT.Fecha DESC;
END;
