-- Tipos: ArticuloPrecioProgramado (CodigoIsla int, CodigoManguera int, Precio1-4 decimal(18,3),
-- Fecha datetime, HoraInicio/HoraFin int, Aplicado bit, IdArticuloPrecioProgramado int)
-- ConfiguracionInicial: IdCompania int, IdCentroVenta int, CodigoIsla int
CREATE OR ALTER PROCEDURE dbo.SP_ArticuloPrecioProgramado
    @Operacion nvarchar(20),
    @Fecha datetime = NULL,
    @Aplicado bit = NULL,
    @HoraInicio int = NULL,
    @HoraFin int = NULL,
    @CodigoIsla int = NULL,
    @CodigoManguera int = NULL,
    @Precio1 decimal(18, 3) = NULL,
    @Precio2 decimal(18, 3) = NULL,
    @Precio3 decimal(18, 3) = NULL,
    @Precio4 decimal(18, 3) = NULL,
    @FechaTexto varchar(30) = NULL,
    @HoraInicioUpdate int = NULL,
    @HoraFinUpdate int = NULL,
    @AplicadoUpdate bit = NULL,
    @IdArticuloPrecioProgramado int = NULL,
    @CodigoIslaWhere int = NULL,
    @IdCompania int = NULL,
    @IdCentroVenta int = NULL,
    @CodigoIslaScope int = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT IdArticuloPrecioProgramado, CodigoIsla, IdManguera, CodigoManguera, Precio1, Precio2,
               Precio3, Precio4, Fecha, HoraInicio, HoraFin, Aplicado
        FROM ArticuloPrecioProgramado WITH(NOLOCK)
        WHERE ArticuloPrecioProgramado.Fecha = @Fecha
        AND ArticuloPrecioProgramado.Aplicado = @Aplicado
        AND ArticuloPrecioProgramado.HoraInicio <= @HoraInicio
        AND ArticuloPrecioProgramado.HoraFin >= @HoraFin
        AND ArticuloPrecioProgramado.CodigoIsla = @CodigoIsla;
        RETURN;
    END;

    IF @Operacion = N'LIST_BY_ISLA'
    BEGIN
        SET NOCOUNT ON;
        SELECT IdArticuloPrecioProgramado, CodigoIsla, IdManguera, CodigoManguera, Precio1, Precio2,
               Precio3, Precio4, Fecha, HoraInicio, HoraFin, Aplicado
        FROM ArticuloPrecioProgramado WITH(NOLOCK)
        WHERE CodigoIsla = @CodigoIsla;
        RETURN;
    END;

    IF @Operacion = N'DELETE_BY_ISLA'
    BEGIN
        DELETE FROM dbo.ArticuloPrecioProgramado WHERE CodigoIsla = @CodigoIsla;
        RETURN;
    END;

    IF @Operacion = N'UPDATE'
    BEGIN
        UPDATE dbo.ArticuloPrecioProgramado
        SET CodigoIsla = @CodigoIsla,
            CodigoManguera = @CodigoManguera,
            Precio1 = @Precio1,
            Precio2 = @Precio2,
            Precio3 = @Precio3,
            Precio4 = @Precio4,
            Fecha = CONVERT(datetime, @FechaTexto, 120),
            HoraInicio = @HoraInicioUpdate,
            HoraFin = @HoraFinUpdate,
            Aplicado = @AplicadoUpdate
        WHERE IdArticuloPrecioProgramado = @IdArticuloPrecioProgramado
          AND CodigoIsla = @CodigoIslaWhere;
        RETURN;
    END;

    RAISERROR(N'SP_ArticuloPrecioProgramado: operacion no soportada.', 16, 1);
END;
