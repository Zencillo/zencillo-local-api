-- Regenerado tipado desde de329bd:app/modules/invoice/queries/loyalty_by_invoice.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_LoyaltyByInvoice
    @p1 nvarchar(max) = NULL,
    @p2 int = NULL,
    @p3 VARCHAR(20) = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Ids XML = CONVERT(XML, CONVERT(nvarchar(max), @p1));
    SELECT FCF.IdFacturaCliente, FCF.Acumulado, FCF.Redimido, FCF.BalanceActual, FCF.PuntosActivos, FCF.IdentificacionFidelizado, FCF.NombreFidelizado, FCF.Mensaje, FCF.Fecha, FCF.ValorRedimido, FCF.IdTransaccion, FCF.Estado, FCF.ValorAcumulado, FCF.idtipoidentificacion, FCF.TipoPrograma, FCF.IdTipoIdentificacionPromocion, FCF.NombreClientePromocion, FCF.IdentificacionPromocion, FCF.IdTipoVehiculo
    FROM dbo.FacturaClienteFidelizada AS FCF WITH (NOLOCK)
    WHERE FCF.IdFacturaCliente IN (
        SELECT X.V.value('(text())[1]', 'int') FROM @Ids.nodes('/Ids/Id') AS X(V)
    )
    AND (@p2 = 0 OR (FCF.Acumulado > 0 OR FCF.Redimido > 0));
END;
