-- Regenerado tipado desde de329bd:app/modules/license/queries/update_initial_settings.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_UpdateInitialSettings
    @p1 bit = NULL,
    @p2 varchar(2000) = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.ConfiguracionInicial SET utilizaFidelizacion = @p1, MensajeCompania = @p2;
END;
