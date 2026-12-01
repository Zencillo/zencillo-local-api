-- Tipos DEMO: ClienteOffLine.Identificacion varchar(50); PlacaIdentificadorOffline.Identificador varchar(50);
-- ClientePlacaOffLine.Placa varchar(20); integracion_cliente.tipointegracion int, estado bit
CREATE OR ALTER PROCEDURE dbo.SP_ClienteOffline
    @Operacion nvarchar(20),
    @Identificacion varchar(100) = NULL,
    @Placa varchar(100) = NULL,
    @Identificador varchar(100) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'GET_BY_ID'
    BEGIN
        SET NOCOUNT ON;
        SELECT
          c.[Identificacion],
          c.[NombreCliente],
          c.[IdGrupoEmpresarial],
          c.[GrupoEmpresarial],
          c.[Telefono],
          c.[Correo] AS [ClienteCorreo],
          c.[DigVef],
          c.[Verificado],
          c.[CodTipo],
          ISNULL(integracion.tipointegracion,0) as tipoIntegracion
        FROM [ClienteOffLine] c
        left join
        [integracion_cliente] as integracion on c.Identificacion = integracion.identificacion and integracion.estado = 1
        WHERE c.[Identificacion] = @Identificacion;
        RETURN;
    END;

    IF @Operacion = N'GET_BY_PLATE'
    BEGIN
        SET NOCOUNT ON;
        SELECT c.[Identificacion],
               c.[NombreCliente],
               c.[IdGrupoEmpresarial],
               c.[GrupoEmpresarial],
               c.[Telefono],
               c.[Correo] AS ClienteCorreo,
               c.[DigVef],
               c.[Verificado],
               c.[CodTipo],
               p.[Placa],
               ISNULL(integracion.tipointegracion,0) as tipoIntegracion
        FROM [ClienteOffLine] c
        LEFT JOIN [ClientePlacaOffLine] p
        ON c.[Identificacion] = p.[Identificacion]
        left join
        [integracion_cliente] as integracion on c.Identificacion = integracion.identificacion and integracion.estado = 1
        WHERE p.[Placa] = @Placa;
        RETURN;
    END;

    IF @Operacion = N'GET_BY_TAG'
    BEGIN
        SET NOCOUNT ON;
        SELECT ClientePlacaOffLine.Placa,
        ClientePlacaOffLine.Identificador,
        ClienteOffLine.Identificacion,
        ClienteOffLine.Correo AS 'ClienteCorreo',
        ClienteOffLine.NombreCliente,
        ClienteOffLine.IdGrupoEmpresarial,
        ClienteOffLine.GrupoEmpresarial,
        ClienteOffLine.Telefono,
        ClienteOffLine.DigVef,
        ISNULL(integracion.tipointegracion,0) as tipoIntegracion
        FROM PlacaIdentificadorOffline
        INNER JOIN ClientePlacaOffLine ON ClientePlacaOffLine.Placa = PlacaIdentificadorOffline.Placa
        INNER JOIN ClienteOffLine ON ClienteOffLine.Identificacion = ClientePlacaOffLine.Identificacion
        left join
        [integracion_cliente] as integracion on ClienteOffLine.Identificacion = integracion.identificacion and integracion.estado = 1
        WHERE PlacaIdentificadorOffline.Identificador = @Identificador;
        RETURN;
    END;

    IF @Operacion = N'LOCK'
    BEGIN
        SELECT Identificacion
        FROM dbo.ClienteOffLine WITH (UPDLOCK, HOLDLOCK)
        WHERE Identificacion = @Identificacion;
        RETURN;
    END;

    RAISERROR(N'SP_ClienteOffline: operacion no soportada.', 16, 1);
END;
