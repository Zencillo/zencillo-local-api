-- Regenerado tipado desde de329bd:app/modules/shift/queries/open_zeta.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_OpenZeta
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 bit = NULL,
    @p4 bit = NULL,
    @p5 bit = NULL,
    @p6 bit = NULL,
    @p7 bit = NULL,
    @p8 bit = NULL,
    @p9 varchar(150) = NULL,
    @p10 varchar(50) = NULL,
    @p11 bit = NULL,
    @p12 bit = NULL,
    @p13 varchar(10) = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO [dbo].[JornadaZeta]
        ([Fecha],[HoraApertura],[Abierta],[SincronizoApertura],
        [SincronizoCierre],[SincronizoLecturasIniciales],[SincronizoLecturasFinales],
        [SincronizoTotalOperaciones],[Empleado],[ContrasenaEmpleado],
        [ManejaConsola],[GuardaVariacion],[CodCapturadorApertura])
        VALUES
        (@p1, @p2, @p3, @p4,
        @p5, @p6, @p7,
        @p8, @p9, @p10,
        @p11, @p12, @p13);
END;
