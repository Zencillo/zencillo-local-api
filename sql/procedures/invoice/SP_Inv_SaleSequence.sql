-- Regenerado tipado desde de329bd:app/modules/invoice/queries/sale_sequence.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_SaleSequence
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    EXEC dbo.halla_consecutivo_venta @nIsla = @p4, @nnumCapturador = @p5;
END;
