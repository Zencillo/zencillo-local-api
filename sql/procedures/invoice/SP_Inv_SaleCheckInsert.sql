-- Regenerado tipado desde de329bd:app/modules/invoice/queries/sale_check_insert.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_SaleCheckInsert
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 varchar(200) = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 varchar(30) = NULL,
    @p8 int = NULL,
    @p9 varchar(100) = NULL,
    @p10 varchar(50) = NULL,
    @p11 varchar(30) = NULL,
    @p12 varchar(100) = NULL,
    @p13 bit = NULL,
    @p14 bit = NULL,
    @p15 bit = NULL,
    @p16 bit = NULL,
    @p17 int = NULL,
    @p18 bit = NULL,
    @p19 varchar(50) = NULL,
    @p20 varchar(10) = NULL,
    @p21 varchar(100) = NULL,
    @p22 varchar(5000) = NULL,
    @p23 varchar(max) = NULL,
    @p24 int = NULL,
    @p25 int = NULL,
    @p26 varchar(50) = NULL,
    @p27 bit = NULL,
    @p28 bit = NULL,
    @p29 varchar(500) = NULL,
    @p30 bit = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.CheckVentasEstacion
    (IdTurno,IdVentaEstacion,CodigoIsla,Peticion,Cara,Estado,FormaPago,
     FechaProximaRevision,ROM,ClavePrepago,IdentificacionConductor,NombreConductor,
     IdentPasaporte,TotalFleet,GeneraNotaEntrega,VentaCHIPIslero,IdAuthOffline,
     FacturarConductor,BarCodeAutomotor,TipoAuth,IdTransaccionCupo,DatosTransaccion,
     DatosPreciosEDS,idtipovehiculo,clienteQR,manifiesto,generaTicketEfectivoEDS,
     es_credito_contingencia,uid,acumulapuntos)
    VALUES (@p1,@p2,@p3,@p4,@p5,@p6,@p7,@p8,@p9,@p10,@p11,@p12,@p13,@p14,@p15,@p16,@p17,@p18,@p19,@p20,@p21,@p22,@p23,@p24,@p25,@p26,@p27,@p28,@p29,@p30);
    SELECT CAST(1 AS INT) affectedRows;
END;
