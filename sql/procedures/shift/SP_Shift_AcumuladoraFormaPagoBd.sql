-- Regenerado tipado desde de329bd:app/modules/shift/queries/acumuladora_forma_pago_bd.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_AcumuladoraFormaPagoBd
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT 
            AcumuladoraFormaPago.NombreFormaPago AS NombreFormaPago,
            SUM(AcumuladoraFormaPago.Valor) AS sum_Valor,
            AcumuladoraFormaPago.Codigo AS Codigo
          FROM AcumuladoraFormaPago WITH(NOLOCK)
          WHERE AcumuladoraFormaPago.IdTurno = @p1
          GROUP BY AcumuladoraFormaPago.NombreFormaPago, AcumuladoraFormaPago.Codigo
          ORDER BY Codigo ASC;
END;
