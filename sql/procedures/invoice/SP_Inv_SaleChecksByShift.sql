-- Regenerado tipado desde de329bd:app/modules/invoice/queries/sale_checks_by_shift.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_SaleChecksByShift
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT 
            CheckVentasEstacion.IdVentaEstacion AS IdVentaEstacion,    
            CheckVentasEstacion.Cara AS Cara,    
            CheckVentasEstacion.Estado AS Estado,    
            CheckVentasEstacion.IdTurno AS IdTurno,    
            FacturaCliente.IdDocumento AS IdDocumento
        FROM 
            FacturaCliente
            RIGHT OUTER JOIN
            CheckVentasEstacion
            ON CheckVentasEstacion.IdVentaEstacion = FacturaCliente.IdVentaEstacion
            AND FacturaCliente.IdTurno = CheckVentasEstacion.IdTurno
        WHERE 
            CheckVentasEstacion.IdTurno = @p1
            AND FacturaCliente.IdDocumento IS NULL
            AND (CheckVentasEstacion.Estado = 0 OR CheckVentasEstacion.Estado = 1)
    ORDER BY IdVentaEstacion DESC;
END;
