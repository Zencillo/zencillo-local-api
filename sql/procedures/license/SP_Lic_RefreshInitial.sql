-- Regenerado tipado desde de329bd:app/modules/license/queries/refresh_initial.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_RefreshInitial
    @p1 varchar(2000) = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.ConfiguracionInicial SET utilizaFidelizacion = 1, MensajeCompania = @p1;
END;
