-- Regenerado tipado desde de329bd:app/modules/license/queries/pos_startup.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_PosStartup
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
        [CodigoPunto],
        [IdCompania],
        [IdPuntoVenta],
        [CodigoIsla],
        [NumeroPunto],
        [Descripcion],
        [AplicaSAP],
        [Mascara],
        [GateWay],
        [ConsecutivoVentaEstacion],
        [ImprimirCierreTurno],
        [LecturasMangueras],
        [Combustibles],
        [Canastilla],
        [FormasPago],
        [Consignaciones],
        [ManejaPinPad],
        [IP],
        [Puerto],
        [RedTransaccionalBancaria],
        [IdConfiguracion],
        [IPCapturador],
        [PuertoEnvio],
        [NumReintentos],
        [TiempoEspera],
        [ComPinPad],
        [ComParidad],
        [ComBitDato],
        [ComBitParada],
        [ComVelocidad],
        [TipoConexionPinPad],
        [TamanoLetraImpresion],
        [TypeDataphone]
    FROM ConfiguracionPOS;
END;
