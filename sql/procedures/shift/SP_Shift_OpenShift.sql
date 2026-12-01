-- Regenerado tipado desde de329bd:app/modules/shift/queries/open_shift.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_OpenShift
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 bit = NULL,
    @p7 varchar(50) = NULL,
    @p8 bit = NULL,
    @p9 bit = NULL,
    @p10 int = NULL,
    @p11 int = NULL,
    @p12 bit = NULL,
    @p13 bit = NULL,
    @p14 bit = NULL,
    @p15 varchar(200) = NULL,
    @p16 varchar(50) = NULL,
    @p17 nvarchar(max) = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO [dbo].[TurnoEmpleado]
          ([FechaZeta],[Isla],[Fecha],[HoraApertura],[HoraCierre],[Abierto],
          [Identificacion],[SincronizoApertura],[SincronizoCierre],
          [NumeroDeTurno],[SincronizoLecturasIniciales],[SincronizoLecturasFinales],
          [SincronizoTotalOperaciones],[Empleado],[ContrasenaEmpleado],[FechaCierre],[XMLApertura])
        VALUES
          (
            @p1,
            @p2,
            @p3,
            @p4,
            @p5,
            @p6,
            @p7,
            @p8,
            @p9,
            (SELECT ISNULL(MAX(NumeroDeTurno),0) + 1 FROM [dbo].[TurnoEmpleado] WHERE Fecha = @p10 AND Isla = @p11),
            @p12,
            @p13,
            @p14,
            @p15,
            @p16,
            0,
            @p17
          );
END;
