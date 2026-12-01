CREATE OR ALTER PROCEDURE dbo.SP_Bridge_AuditoriaContingencia
    @Operacion nvarchar(20),
    @Fecha varchar(32) = NULL,
    @Proceso varchar(128) = NULL,
    @Usuario varchar(128) = NULL,
    @Descripcion varchar(1024) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT id, fecha, proceso, usuario, descripcion
        FROM dbo.AuditoriaContingencia WITH(NOLOCK);
        RETURN;
    END;
    IF @Operacion = N'INSERT'
    BEGIN
        INSERT INTO dbo.AuditoriaContingencia (Fecha, Proceso, Usuario, Descripcion)
        VALUES (@Fecha, @Proceso, @Usuario, @Descripcion);
        RETURN;
    END;
    RAISERROR(N'SP_Bridge_AuditoriaContingencia: operacion no soportada.', 16, 1);
END;
