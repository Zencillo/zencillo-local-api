EXEC dbo.SP_Predespacho
    @Operacion = N'CANCEL',
    @IdPredespachoCliente = ?,
    @IdCompania = ?,
    @IdCentroVenta = ?,
    @Isla = ?;
