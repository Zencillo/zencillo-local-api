-- Regenerado tipado desde de329bd:app/modules/license/queries/insert_capturer_setting.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_InsertCapturerSetting
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 varchar(100) = NULL,
    @p5 varchar(max) = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.ConfiguracionCapturador (Llave, Valor) VALUES (@p4, @p5);
END;
