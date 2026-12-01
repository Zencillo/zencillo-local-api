-- Regenerado tipado desde de329bd:app/modules/invoice/queries/external_authorizations.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_ExternalAuthorizations
    @p1 XML = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Caras XML = @p1;
    SELECT AE.IdAutorizacion, AE.IdCompania, AE.Informacion, AE.Process, AE.Mensaje,
      AE.FechaEjecucion, AE.FechaInsercion, AE.Autorizado, AE.Cara
    FROM dbo.AutorizacionExterna AE WITH (NOLOCK)
    WHERE AE.IdCompania = @p2 AND AE.Cara IN (
      SELECT N.value('.', 'INT') FROM @Caras.nodes('/Ids/Id') T(N))
      AND AE.Process = 0
    ORDER BY AE.FechaInsercion DESC;
END;
