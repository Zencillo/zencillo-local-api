-- Tipos DEMO: predespacho_cliente (idpredespachocliente int, estado int, idturno int, descuento decimal(17,7), ...);
-- CaraIsla.CodigoCara/CodigoIsla int; ConfiguracionInicial.IdCompania/IdCentroVenta/CodigoIsla int;
-- Reutiliza dbo.sp_InsertarPredespacho sin modificarlo.
CREATE OR ALTER PROCEDURE dbo.SP_Predespacho
    @Operacion nvarchar(20),
    @IdPredespachoCliente int = NULL,
    @IdCompania int = NULL,
    @IdCentroVenta int = NULL,
    @Isla int = NULL,
    @Cara int = NULL,
    @Island int = NULL,
    @Company int = NULL,
    @Center int = NULL,
    @nCara int = NULL,
    @sIdentificacion varchar(50) = NULL,
    @sNombre nvarchar(150) = NULL,
    @xDescuento decimal(17, 7) = NULL,
    @bono_premio bit = NULL,
    @sFormaPago varchar(50) = NULL,
    @Estado int = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT idpredespachocliente, bono_premio, cara, identificacion, nombre, estado,
               fechacreacion, fechamodificacion, idturno, ISNULL(descuento, 0) AS descuento
        FROM dbo.predespacho_cliente WITH (NOLOCK)
        WHERE estado = 0
        ORDER BY fechacreacion DESC;
        RETURN;
    END;

    IF @Operacion = N'CANCEL'
    BEGIN
        UPDATE dbo.predespacho_cliente SET estado = 2, fechamodificacion = SYSDATETIME()
        WHERE idpredespachocliente = @IdPredespachoCliente;
        RETURN;
    END;

    IF @Operacion = N'SET_STATE'
    BEGIN
        -- Bridge original: sin guard de estación.
        UPDATE dbo.predespacho_cliente
        SET estado = @Estado, fechamodificacion = SYSDATETIME()
        WHERE idpredespachocliente = @IdPredespachoCliente;
        RETURN;
    END;

    IF @Operacion = N'REGISTER'
    BEGIN
        EXEC dbo.sp_InsertarPredespacho
            @nCara = @nCara,
            @sIdentificacion = @sIdentificacion,
            @sNombre = @sNombre,
            @xDescuento = @xDescuento,
            @bono_premio = @bono_premio,
            @sFormaPago = @sFormaPago;
        RETURN;
    END;

    RAISERROR(N'SP_Predespacho: operacion no soportada.', 16, 1);
END;
