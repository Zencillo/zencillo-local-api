-- Regenerado tipado desde de329bd:app/modules/invoice/queries/face_state.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_FaceState
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CVE.IdVentaEstacion, CVE.Cara, CVE.Estado, CVE.IdTurno,
           FC.IdDocumento, V.Estado AS EstadoVenta
    FROM dbo.FacturaCliente FC WITH (NOLOCK)
    RIGHT JOIN dbo.CheckVentasEstacion CVE WITH (NOLOCK)
      ON CVE.IdVentaEstacion = FC.IdVentaEstacion AND FC.IdTurno = CVE.IdTurno
    INNER JOIN dbo.Venta V WITH (NOLOCK) ON CVE.IdVentaEstacion = V.CodigoVenta
    WHERE CVE.Cara = @p1 AND CVE.IdTurno = @p2 AND FC.IdDocumento IS NULL
      AND CVE.Estado = 0 AND CVE.CodigoIsla = @p3
    ORDER BY CVE.IdVentaEstacion DESC;
END;
