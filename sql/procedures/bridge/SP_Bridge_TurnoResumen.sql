CREATE OR ALTER PROCEDURE dbo.SP_Bridge_TurnoResumen
    @IdTurno int
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
      (SELECT ISNULL(SUM(Valor), 0) FROM dbo.AcumuladoraFormaPago WITH(NOLOCK)
       WHERE IdTurno = @IdTurno AND Codigo = 4) AS TotalEfectivo,
      (SELECT ISNULL(SUM(ValorBillete), 0) + ISNULL(SUM(ValorMoneda), 0)
       FROM dbo.BolsasTurno WITH(NOLOCK) WHERE IdTurno = @IdTurno) AS TotalConsignacion,
      (SELECT ISNULL(SUM(AcmCashBackTurno.Total), 0) FROM dbo.FormaPago
       INNER JOIN dbo.AcmCashBackTurno ON FormaPago.Codigo = AcmCashBackTurno.CodigoFP
       WHERE AcmCashBackTurno.IdTurno = @IdTurno) AS TotalCashback,
      (SELECT ISNULL(SUM(gasto_turno.valor), 0) FROM dbo.gasto_turno
       WHERE gasto_turno.IdTurno = @IdTurno) AS TotalGasto,
      (SELECT ISNULL((SELECT TOP 1 CAST(CodigoBolsa AS INT) + 1
       FROM dbo.BolsasTurno WITH(NOLOCK) WHERE IdTurno = @IdTurno
       ORDER BY CAST(CodigoBolsa AS INT) DESC), 1)) AS SiguienteCodigoBolsa;
END;
