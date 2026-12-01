-- Tipos: Articulo.IdArticulo int; CaraIsla.CodigoIsla int
CREATE OR ALTER PROCEDURE dbo.SP_MangueraPorArticulo
    @Filtrar bit,
    @IdArticulo int = NULL,
    @CodigoIsla int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
      MangueraTanque.IdManguera AS IdManguera,
      MangueraTanque.CodigoManguera AS CodigoManguera,
      MangueraTanque.IdCara AS IdCara,
      CaraIsla.IdIsla AS IdIsla,
      CaraIsla.CodigoIsla AS CodigoIsla,
      Combustible.CodigoArticulo AS CodigoArticulo,
      CaraIsla.Descripcion AS Descripcion
    FROM
      Articulo,
      CaraIsla,
      Combustible,
      MangueraTanque
    WHERE
      Combustible.IdCombustible = MangueraTanque.IdCombustible
      AND Articulo.CodigoArticulo = Combustible.CodigoArticulo
      AND CaraIsla.IdCara = MangueraTanque.IdCara
      AND (@Filtrar = 0 OR (Articulo.IdArticulo = @IdArticulo AND CaraIsla.CodigoIsla = @CodigoIsla));
END;
