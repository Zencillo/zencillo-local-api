-- Tipos: dbo.gasto_tipo (idcompania int, idgastotipo int, gastotipo varchar(50),
-- contabilidadcuenta varchar(50), estado bit, fechacreacion/fechamodificacion/fechaultimomovimiento datetime)
CREATE OR ALTER PROCEDURE dbo.SP_GastoTipo
    @Operacion nvarchar(20),
    @idgastotipo int = NULL,
    @idcompania int = NULL,
    @gastotipo varchar(50) = NULL,
    @contabilidadcuenta varchar(50) = NULL,
    @estado bit = NULL,
    @fechacreacion varchar(30) = NULL,
    @fechamodificacion varchar(30) = NULL,
    @fechaultimomovimiento varchar(30) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT * FROM gasto_tipo WHERE estado = 1;
        RETURN;
    END;

    IF @Operacion = N'DELETE'
    BEGIN
        DELETE FROM dbo.gasto_tipo;
        RETURN;
    END;

    IF @Operacion = N'INSERT'
    BEGIN
        INSERT INTO dbo.gasto_tipo (
            idgastotipo, idcompania, gastotipo, contabilidadcuenta, estado,
            fechacreacion, fechamodificacion, fechaultimomovimiento
        ) VALUES (
            @idgastotipo, @idcompania, @gastotipo, @contabilidadcuenta, @estado,
            CONVERT(datetime, @fechacreacion, 126),
            CONVERT(datetime, @fechamodificacion, 126),
            CONVERT(datetime, @fechaultimomovimiento, 126)
        );
        RETURN;
    END;

    RAISERROR(N'SP_GastoTipo: operacion no soportada.', 16, 1);
END;
