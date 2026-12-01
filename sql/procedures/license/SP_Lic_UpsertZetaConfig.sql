-- Regenerado tipado desde de329bd:app/modules/license/queries/upsert_zeta_config.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_UpsertZetaConfig
    @p1 bit = NULL,
    @p2 bit = NULL,
    @p3 bit = NULL,
    @p4 varchar(32) = NULL,
    @p5 varchar(32) = NULL
WITH ENCRYPTION
AS
BEGIN
    DECLARE @ManejaZeta bit = @p1, @ZetaAutomatica bit = @p2, @ManejaConsola bit = @p3,
            @HoraInicio varchar(32) = @p4, @HoraFin varchar(32) = @p5;
    IF EXISTS (SELECT 1 FROM dbo.ConfiguracionGeneral WITH (UPDLOCK, HOLDLOCK))
        UPDATE dbo.ConfiguracionGeneral
        SET ManejaZeta = @ManejaZeta, ZetaAutomatica = @ZetaAutomatica,
            ManejaConsola = @ManejaConsola, HoraInicioZetaAutomatica = @HoraInicio,
            HoraFinZetaAutomatica = @HoraFin;
    ELSE
        INSERT INTO dbo.ConfiguracionGeneral
            (ManejaZeta, ZetaAutomatica, ManejaConsola, HoraInicioZetaAutomatica, HoraFinZetaAutomatica)
        VALUES (@ManejaZeta, @ZetaAutomatica, @ManejaConsola, @HoraInicio, @HoraFin);
END;
