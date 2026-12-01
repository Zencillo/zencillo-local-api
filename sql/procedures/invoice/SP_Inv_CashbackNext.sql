-- Regenerado tipado desde de329bd:app/modules/invoice/queries/cashback_next.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_CashbackNext
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT ISNULL((SELECT TOP 1 CAST(CBT.numero AS INT) + 1
      FROM dbo.CashBackTurno CBT WITH (NOLOCK)
      WHERE CBT.IdTurno = @p1
      ORDER BY CAST(CBT.numero AS INT) DESC), 1) AS siguienteNumero;
END;
