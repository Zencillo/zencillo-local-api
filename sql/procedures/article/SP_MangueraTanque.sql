-- Tipos: MangueraTanque.IdManguera int, Precio varchar(7)
CREATE OR ALTER PROCEDURE dbo.SP_MangueraTanque
    @Operacion nvarchar(20),
    @IdManguera int = NULL,
    @Precio varchar(7) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT [IdManguera], [CodigoManguera], [Descripcion], [Grado],
               [IdTanque], [Tanque], [IdCombustible], [IdCara], [IdLector],
               [IdCentroVentaLectores], [Precio], [CantidadDecimalesPrecio], [NumeroProducto]
        FROM [MangueraTanque];
        RETURN;
    END;

    IF @Operacion = N'UPDATE_PRECIO'
    BEGIN
        UPDATE MangueraTanque SET Precio = @Precio WHERE IdManguera = @IdManguera;
        RETURN;
    END;

    RAISERROR(N'SP_MangueraTanque: operacion no soportada.', 16, 1);
END;
