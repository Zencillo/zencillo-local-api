CREATE OR ALTER PROCEDURE dbo.SP_Bridge_BolsaTurno
    @IdTurno int,
    @CodigoBolsa varchar(32),
    @ValorBillete float,
    @ValorMoneda float,
    @FechaZeta varchar(32),
    @HoraTurno varchar(32),
    @Sincronizo int,
    @Nota varchar(512)
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.BolsasTurno
    (IdTurno, CodigoBolsa, ValorBillete, ValorMoneda, FechaZeta, HoraTurno, Sincronizo, Nota)
    VALUES (@IdTurno, @CodigoBolsa, @ValorBillete, @ValorMoneda, @FechaZeta, @HoraTurno, @Sincronizo, @Nota);
END;
