-- Regenerado tipado desde de329bd:app/modules/license/queries/insert_certifier_setting.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_InsertCertifierSetting
    @p1 varchar(100) = NULL,
    @p2 varchar(max) = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.ConfiguracionCapturador (Llave, Valor) VALUES (@p1, @p2);
END;
