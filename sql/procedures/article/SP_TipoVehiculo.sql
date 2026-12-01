-- Tipos: dbo.tipo_vehiculo (idtipovehiculo int, tipovehiculo varchar(50))
CREATE OR ALTER PROCEDURE dbo.SP_TipoVehiculo
    @Operacion nvarchar(20),
    @idtipovehiculo int = NULL,
    @tipovehiculo varchar(50) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT idtipovehiculo, tipovehiculo FROM tipo_vehiculo;
        RETURN;
    END;

    IF @Operacion = N'DELETE'
    BEGIN
        DELETE FROM dbo.tipo_vehiculo;
        RETURN;
    END;

    IF @Operacion = N'INSERT'
    BEGIN
        INSERT INTO dbo.tipo_vehiculo (idtipovehiculo, tipovehiculo)
        VALUES (@idtipovehiculo, @tipovehiculo);
        RETURN;
    END;

    RAISERROR(N'SP_TipoVehiculo: operacion no soportada.', 16, 1);
END;
