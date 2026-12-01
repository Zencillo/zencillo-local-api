-- Regenerado tipado desde de329bd:app/modules/invoice/queries/promotions_by_invoice.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_PromotionsByInvoice
    @p1 nvarchar(max) = NULL,
    @p2 VARCHAR(20) = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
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
    AND (
        ISNULL(FCF.IdTipoIdentificacionPromocion, 0) <> 0
        OR ISNULL(LTRIM(RTRIM(FCF.NombreClientePromocion)), '') <> ''
        OR ISNULL(LTRIM(RTRIM(FCF.IdentificacionPromocion)), '') <> ''
        OR ISNULL(FCF.IdTipoVehiculo, 0) <> 0
    );
END;
