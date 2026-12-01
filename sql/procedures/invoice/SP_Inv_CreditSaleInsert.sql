-- Regenerado tipado desde de329bd:app/modules/invoice/queries/credit_sale_insert.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_CreditSaleInsert
    @p1 varchar(100) = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 varchar(100) = NULL,
    @p5 varchar(30) = NULL,
    @p6 bit = NULL,
    @p7 int = NULL,
    @p8 varchar(50) = NULL,
    @p9 varchar(10) = NULL,
    @p10 bit = NULL,
    @p11 varchar(500) = NULL,
    @p12 varchar(10) = NULL,
    @p13 int = NULL,
    @p14 bit = NULL,
    @p15 varchar(2000) = NULL,
    @p16 varchar(100) = NULL,
    @p17 int = NULL,
    @p18 varchar(500) = NULL,
    @p19 decimal(17,7) = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.VentasCupo
    (IdTransaccion,IdTurno,IdVentaEstacion,Placa,IdentificacionCliente,Estado,Cara,
     ClavePrepago,TipoEnvio,RealizoConsolidacion,Descripcion,TipoAutorizacion,CupoExterno,
     EnvioCupoExterno,ResultadoCupoExterno,Manifiesto,Reintentos,uid,valorautorizado)
    VALUES (@p1,@p2,@p3,@p4,@p5,@p6,@p7,@p8,@p9,@p10,@p11,@p12,@p13,@p14,@p15,@p16,@p17,@p18,@p19);
    SELECT CAST(1 AS INT) affectedRows;
END;
