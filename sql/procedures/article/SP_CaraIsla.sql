-- Tipos: CaraIsla.IdIsla int, NumeroCapturador int
CREATE OR ALTER PROCEDURE dbo.SP_CaraIsla
    @IsMultiIsla bit,
    @IdIsla int,
    @NumeroCapturadorFiltro int,
    @NumeroCapturadorIgual int
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
      [IdCara],
      [CodigoCara],
      [ModoCara],
      [Descripcion],
      [IdSurtidor],
      [CodigoSurtidor],
      [IdIsla],
      [CodigoIsla],
      [POS],
      [Totalizadores],
      [NumeroCapturador]
    FROM [CaraIsla]
    WHERE (@IsMultiIsla = 1 OR IdIsla = @IdIsla)
      AND (@NumeroCapturadorFiltro <= 0 OR NumeroCapturador = @NumeroCapturadorIgual);
END;
