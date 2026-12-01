-- Regenerado tipado desde de329bd:app/modules/invoice/queries/cashback_rows.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_CashbackRows
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 int = NULL,
    @p8 int = NULL,
    @p9 int = NULL,
    @p10 int = NULL
WITH ENCRYPTION
AS
BEGIN
    EXEC dbo.GetCashBack
      @pIdTurno = @p7, @pIdCashBack = @p8, @pNumero = @p9, @pTop = @p10;
END;
