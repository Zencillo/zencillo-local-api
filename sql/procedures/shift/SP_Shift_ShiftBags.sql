-- Regenerado tipado desde de329bd:app/modules/shift/queries/shift_bags.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_ShiftBags
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT BolsasTurno.IdTurno AS IdTurno,
           BolsasTurno.CodigoBolsa AS CodigoBolsa,
           BolsasTurno.ValorBillete AS ValorBillete,
           BolsasTurno.ValorMoneda AS ValorMoneda,
           BolsasTurno.Nota AS Nota
    FROM BolsasTurno WITH(NOLOCK)
    WHERE BolsasTurno.IdTurno = @p1
    ORDER BY CodigoBolsa ASC;
END;
