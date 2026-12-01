-- Regenerado tipado desde de329bd:app/modules/license/queries/medianet_configuration.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_MedianetConfiguration
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
      id,
      ip,
      mascara,
      gateway,
      hostPrinciR1Ip,
      hostPrinciR1Puerto,
      hostAlterR1Ip,
      hostAlterR1Puerto,
      hostPrinciR2Ip,
      hostPrinciR2Puerto,
      hostAlterR2Ip,
      hostAlterR2Puerto,
      puertoEscucha
    FROM ConfiguracionMediaNet
    WHERE id = 1;
END;
