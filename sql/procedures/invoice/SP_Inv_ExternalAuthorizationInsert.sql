-- Generado desde app/modules/invoice/queries/external_authorization_insert.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_ExternalAuthorizationInsert
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 varchar(max) = NULL,
    @p5 int = NULL,
    @p6 varchar(max) = NULL,
    @p7 datetime = NULL,
    @p8 datetime = NULL,
    @p9 int = NULL,
    @p10 int = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.AutorizacionExterna
      (IdCompania, Informacion, Process, Mensaje, FechaEjecucion,
       FechaInsercion, Autorizado, Cara)
    VALUES (@p3, @p4, @p5, @p6, @p7, @p8, @p9, @p10);
END;
