-- Valor flexible; longitud alineada a NombreClientePredeterminado varchar(200) en DEMO.
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_ConfiguracionGeneral
    @Llave varchar(100),
    @Valor varchar(200)
WITH ENCRYPTION
AS
BEGIN
    IF @Llave = N'ManejaZeta' UPDATE dbo.ConfiguracionGeneral SET ManejaZeta = @Valor;
    ELSE IF @Llave = N'ManejaConsola' UPDATE dbo.ConfiguracionGeneral SET ManejaConsola = @Valor;
    ELSE IF @Llave = N'ZetaAutomatica' UPDATE dbo.ConfiguracionGeneral SET ZetaAutomatica = @Valor;
    ELSE IF @Llave = N'HoraInicioZetaAutomatica' UPDATE dbo.ConfiguracionGeneral SET HoraInicioZetaAutomatica = @Valor;
    ELSE IF @Llave = N'HoraFinZetaAutomatica' UPDATE dbo.ConfiguracionGeneral SET HoraFinZetaAutomatica = @Valor;
    ELSE IF @Llave = N'VentasPorIslero' UPDATE dbo.ConfiguracionGeneral SET VentasPorIslero = @Valor;
    ELSE IF @Llave = N'ValidaFechaUTC' UPDATE dbo.ConfiguracionGeneral SET ValidaFechaUTC = @Valor;
    ELSE IF @Llave = N'UltimaFechaValidadaUTC' UPDATE dbo.ConfiguracionGeneral SET UltimaFechaValidadaUTC = @Valor;
    ELSE IF @Llave = N'NombreClientePredeterminado' UPDATE dbo.ConfiguracionGeneral SET NombreClientePredeterminado = @Valor;
    ELSE RAISERROR(N'Llave de ConfiguracionGeneral no permitida', 16, 1);
END;
