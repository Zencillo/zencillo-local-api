-- Tipos: ArticuloPrecioProgramadoManual (CodigoIsla int, IdManguera int, CodigoManguera int,
-- Precio decimal(18,3), FechaEnviado datetime, Aplicado bit, IdentificacionEmpleado varchar(15))
CREATE OR ALTER PROCEDURE dbo.SP_ArticuloPrecioProgramadoManual
    @Operacion nvarchar(20),
    @CodigoIsla int = NULL,
    @IdManguera int = NULL,
    @CodigoManguera int = NULL,
    @Precio decimal(18, 3) = NULL,
    @FechaEnviado varchar(30) = NULL,
    @Aplicado bit = NULL,
    @IdentificacionEmpleado varchar(15) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT AP.IdArticuloPrecioProgramadoManual, AP.IdentificacionEmpleado, AP.CodigoIsla, AP.IdManguera,
               AP.CodigoManguera, AP.Precio, AP.FechaEnviado, AP.Aplicado, C.Nombre
        FROM ArticuloPrecioProgramadoManual AS AP
        INNER JOIN MangueraTanque AS MT ON MT.IdManguera = AP.IdManguera
        INNER JOIN Combustible AS C ON C.IdCombustible = MT.IdCombustible
        WHERE AP.CodigoIsla = @CodigoIsla;
        RETURN;
    END;

    IF @Operacion = N'INSERT'
    BEGIN
        INSERT INTO dbo.ArticuloPrecioProgramadoManual
        (CodigoIsla, IdManguera, CodigoManguera, Precio, FechaEnviado, Aplicado, IdentificacionEmpleado)
        VALUES (
            @CodigoIsla, @IdManguera, @CodigoManguera, @Precio,
            CONVERT(datetime, @FechaEnviado, 120), @Aplicado, @IdentificacionEmpleado
        );
        RETURN;
    END;

    RAISERROR(N'SP_ArticuloPrecioProgramadoManual: operacion no soportada.', 16, 1);
END;
