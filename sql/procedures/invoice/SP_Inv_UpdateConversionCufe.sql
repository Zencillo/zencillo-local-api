-- Regenerado tipado desde de329bd:app/modules/invoice/queries/update_conversion_cufe.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_UpdateConversionCufe
    @p1 varchar(100) = NULL,
    @p2 int = NULL,
    @p3 VARCHAR(20) = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.FacturaClienteConversion SET CodigoElectronico = @p1
    WHERE IdFacturaCliente = @p2;
END;
