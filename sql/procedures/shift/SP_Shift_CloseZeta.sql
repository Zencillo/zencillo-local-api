-- Regenerado tipado desde de329bd:app/modules/shift/queries/close_zeta.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_CloseZeta
    @p1 bit = NULL,
    @p2 int = NULL,
    @p3 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE JornadaZeta
        SET Abierta = @p1, HoraCierre = @p2
        WHERE IdJornadaZeta = @p3;
END;
