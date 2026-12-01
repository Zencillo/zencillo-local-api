-- Regenerado tipado desde de329bd:app/modules/shift/queries/acm_desceunto_bd.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_AcmDesceuntoBd
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    select 
            sum(valordescuento) as totaldescuento,
            tipo_descuento AS tipo_descuento
        from 
            facturacliente 
        where 
            IdTurno=@p1 and ValorDescuento > 0
        group by tipo_descuento;
END;
