-- Regenerado tipado desde de329bd:app/modules/license/queries/insert_loyalty_type.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_InsertLoyaltyType
    @p1 int = NULL,
    @p2 varchar(50) = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.ClienteFidelizadoTipo (IdClienteFidelizado, ClienteFidelizado) VALUES (@p1, @p2);
END;
