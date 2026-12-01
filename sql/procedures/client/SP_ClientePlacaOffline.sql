-- Tipos DEMO: ClientePlacaOffLine.Placa varchar(20)
-- Conserva UPDLOCK, HOLDLOCK del guard original. Upserts reutilizan dbo.sp_UpsertClientePlacaOffLine.
CREATE OR ALTER PROCEDURE dbo.SP_ClientePlacaOffline
    @Operacion nvarchar(20),
    @Placa varchar(20) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'GUARD'
    BEGIN
        IF (SELECT COUNT_BIG(*) FROM dbo.ClientePlacaOffLine WITH(UPDLOCK,HOLDLOCK) WHERE Placa=@Placa AND Placa<>'') > 1
            RAISERROR ('La placa tiene varias filas y requiere conciliacion',16,1);
        RETURN;
    END;

    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT Identificacion, Placa, Identificador, Correo
        FROM dbo.ClientePlacaOffLine WITH(NOLOCK);
        RETURN;
    END;

    RAISERROR(N'SP_ClientePlacaOffline: operacion no soportada.', 16, 1);
END;
