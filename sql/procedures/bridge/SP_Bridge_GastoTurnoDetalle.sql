CREATE OR ALTER PROCEDURE dbo.SP_Bridge_GastoTurnoDetalle
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT idgastoturno, gasto_tipo.gastotipo AS gasto,
           gasto_turno.idcompania, idturno, gasto_turno.idgastotipo,
           valor, descripcion, numerofactura, sincronizado
    FROM dbo.gasto_turno
    INNER JOIN dbo.gasto_tipo
      ON gasto_tipo.idgastotipo = gasto_turno.idgastotipo;
END;
