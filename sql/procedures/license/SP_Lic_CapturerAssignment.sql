-- Regenerado tipado desde de329bd:app/modules/license/queries/capturer_assignment.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_CapturerAssignment
    @p1 int = NULL,
    @p2 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT [IdCapturadorCaras], [IdIsla], [NumeroCapturador], [Puerto], [IP]
    FROM [dbo].[CapturadorCaras] WITH(NOLOCK)
    WHERE [IdIsla] = @p1 AND [NumeroCapturador] = @p2;
END;
