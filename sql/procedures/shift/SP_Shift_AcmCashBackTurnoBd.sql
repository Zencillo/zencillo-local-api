-- Regenerado tipado desde de329bd:app/modules/shift/queries/acm_cash_back_turno_bd.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_AcmCashBackTurnoBd
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT 
            AcmCashBackTurno.IdTurno AS IdTurno,
            AcmCashBackTurno.CodigoFP AS CodigoFP,
            AcmCashBackTurno.Valor AS Valor,
            AcmCashBackTurno.Fee AS Fee,
            AcmCashBackTurno.Total AS Total,
            FormaPago.IdFormaPago AS IdFormaPago,
            FormaPago.Nombre AS Nombre,
            FormaPago.Codigo AS Codigo
          FROM FormaPago, AcmCashBackTurno
          WHERE FormaPago.Codigo = AcmCashBackTurno.CodigoFP
            AND AcmCashBackTurno.IdTurno = @p1;
END;
