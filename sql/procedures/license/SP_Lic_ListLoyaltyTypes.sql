-- Regenerado tipado desde de329bd:app/modules/license/queries/list_loyalty_types.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_ListLoyaltyTypes
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT TOP (1000) IdClienteFidelizado, ClienteFidelizado FROM dbo.ClienteFidelizadoTipo;
END;
