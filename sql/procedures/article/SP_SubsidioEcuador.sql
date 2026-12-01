-- Tipos: dbo.SubsidioEcuador (IdArticulo int, SubsidioFactor decimal(12,6), Ano int, Mes int)
CREATE OR ALTER PROCEDURE dbo.SP_SubsidioEcuador
    @Operacion nvarchar(20),
    @IdArticulo int = NULL,
    @SubsidioFactor decimal(12, 6) = NULL,
    @Ano int = NULL,
    @Mes int = NULL,
    @Article varchar(100) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT TOP (1000) [IdArticulo], [SubsidioFactor], [Ano], [Mes]
        FROM SubsidioEcuador;
        RETURN;
    END;

    IF @Operacion = N'GET_FACTOR'
    BEGIN
        SET NOCOUNT ON;
        SELECT
            [IdArticulo],
            [SubsidioFactor],
            [Ano],
            [Mes]
        FROM SubsidioEcuador
        WHERE [IdArticulo] =
            CASE
                WHEN @Article NOT LIKE '%[^0-9]%' AND @Article <> ''
                    THEN CONVERT(INT, @Article)
                ELSE 0
            END
        AND [Ano] = @Ano
        AND [Mes] = @Mes;
        RETURN;
    END;

    IF @Operacion = N'DELETE'
    BEGIN
        DELETE FROM SubsidioEcuador WITH (TABLOCKX);
        RETURN;
    END;

    IF @Operacion = N'INSERT'
    BEGIN
        INSERT INTO SubsidioEcuador ([IdArticulo], [SubsidioFactor], [Ano], [Mes])
        VALUES (@IdArticulo, @SubsidioFactor, @Ano, @Mes);
        RETURN;
    END;

    IF @Operacion = N'UPDATE'
    BEGIN
        UPDATE dbo.SubsidioEcuador
        SET SubsidioFactor = @SubsidioFactor, Ano = @Ano, Mes = @Mes
        WHERE IdArticulo = @IdArticulo;
        RETURN;
    END;

    RAISERROR(N'SP_SubsidioEcuador: operacion no soportada.', 16, 1);
END;
