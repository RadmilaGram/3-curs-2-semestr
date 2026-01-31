-- 1
/*CREATE TABLE Aeroporturi (
    cod INT PRIMARY KEY,
    oras VARCHAR(100)
);

CREATE TABLE Zbor_cod (
    cod INT PRIMARY KEY,
    Denumire_aviacompanie VARCHAR(100)
);

CREATE TABLE Zboruri (
    punctplecare INT,
    punctdestinatie INT,
    ora_plecare TIME,
    ora_sosire TIME,
    cod INT,
    FOREIGN KEY (punctplecare) REFERENCES Aeroporturi(cod),
    FOREIGN KEY (punctdestinatie) REFERENCES Aeroporturi(cod),
    FOREIGN KEY (cod) REFERENCES Zbor_cod(cod)
);

CREATE TABLE Zboruri_disponibile (
    zbor INT,
    data DATE,
    numar_locuri_libere INT,
    pret DECIMAL(10,2),
    PRIMARY KEY (zbor, data),
    FOREIGN KEY (zbor) REFERENCES Zboruri(cod)
);

CREATE TABLE Rezervari (
    cod_rezervare INT PRIMARY KEY AUTO_INCREMENT,
    zbor INT,
    data DATE,
    nume_pasager VARCHAR(100),
    pret DECIMAL(10,2),
    FOREIGN KEY (zbor, data) REFERENCES Zboruri_disponibile(zbor, data)
);
*/

-- 2 сделан в 1

-- 3.
/*DELIMITER $$

CREATE TRIGGER adauga_rezervare
BEFORE INSERT ON Rezervari
FOR EACH ROW
BEGIN
    DECLARE locuri INT;
    DECLARE pret_baza DECIMAL(10,2);

    SELECT numar_locuri_libere, pret INTO locuri, pret_baza
    FROM Zboruri_disponibile
    WHERE zbor = NEW.zbor AND data = NEW.data;

    IF locuri > 0 THEN
        SET NEW.pret = pret_baza;

        -- Уменьшаем количество мест
        UPDATE Zboruri_disponibile
        SET numar_locuri_libere = numar_locuri_libere - 1
        WHERE zbor = NEW.zbor AND data = NEW.data;

        -- Если после вычитания мест < 100, уменьшаем цену
        IF locuri - 1 < 100 THEN
            UPDATE Zboruri_disponibile
            SET pret = pret - 100
            WHERE zbor = NEW.zbor AND data = NEW.data;
        END IF;
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Nu sunt locuri disponibile!';
    END IF;
END$$

DELIMITER ;
*/

-- вызов пункта а в 3 задании

/*INSERT INTO Zboruri_disponibile (zbor, data, numar_locuri_libere, pret)
VALUES (1, '2025-06-03', 1, 1500);*/

/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (1, '2025-06-03', 'Elena Mihailova');*/

-- Мест должно стать 0
-- SELECT * FROM Zboruri_disponibile WHERE zbor = 1 AND data = '2025-06-03';

-- Бронь должна быть добавлена
-- SELECT * FROM Rezervari WHERE zbor = 1 AND data = '2025-06-03';



-- b
/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (101, '2025-06-01', 'Mihai Ionescu');*/
/*UPDATE Zboruri_disponibile
SET numar_locuri_libere = 0
WHERE zbor = 101 AND data = '2025-06-01';*/

-- c
/*UPDATE Zboruri_disponibile
SET numar_locuri_libere = 100, pret = 600
WHERE zbor = 101 AND data = '2025-06-01';*/
/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (101, '2025-06-01', 'Elena Dinu');*/

-- INSERT INTO Zboruri_disponibile (zbor, data, numar_locuri_libere, pret)
-- VALUES (1, '2025-06-04', 0, 2000);
-- резервация
/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (1, '2025-06-04', 'Andrei Petrov');*/


-- Ещё один рейс с 150 местами и ценой 1200
/*INSERT INTO Zboruri_disponibile (zbor, data, numar_locuri_libere, pret)
VALUES (1, '2025-06-02', 150, 1200);*/

-- SELECT * FROM Zboruri_disponibile WHERE zbor = 1 AND data = '2025-06-02';
/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (1, '2025-06-02', 'Maria Ionescu');*/


-- Кол-во мест должно уменьшиться
/*SELECT * FROM Zboruri_disponibile WHERE zbor = 1 AND data = '2025-06-02';

-- Резервация добавлена с ценой 1200
SELECT * FROM Rezervari WHERE zbor = 1 AND data = '2025-06-02';*/



-- d
/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (101, '2025-06-01', 'Vasile Tudor');*/


/*INSERT INTO Zboruri_disponibile (zbor, data, numar_locuri_libere, pret)
VALUES (1, '2025-06-01', 99, 1000);*/

/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (1, '2025-06-01', 'Ivan Ivanov');*/

/*SELECT * FROM Zboruri_disponibile WHERE zbor = 1 AND data = '2025-06-01';*/
/*SELECT * FROM Zboruri_disponibile WHERE zbor = 1 AND data = '2025-06-01';*/

-- INSERT INTO Rezervari (zbor, data, nume_pasager)
-- VALUES (1, '2025-06-01', 'Ion Popescu');


-- Снижение цены и уменьшение мест
-- SELECT * FROM Zboruri_disponibile WHERE zbor = 1 AND data = '2025-06-01';

-- Убедимся, что бронь создана с исходной ценой (до скидки)
-- SELECT * FROM Rezervari WHERE zbor = 1 AND data = '2025-06-01';








-- 4.
/*DELIMITER $$

CREATE PROCEDURE NrRezervariModificate(IN id_zbor INT, IN data_z DATE)
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE c_id INT;
    DECLARE c_pret DECIMAL(10,2);
    DECLARE contor INT DEFAULT 0;

    DECLARE rezervari CURSOR FOR
        SELECT cod_rezervare, pret FROM Rezervari
        WHERE zbor = id_zbor AND data = data_z;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    OPEN rezervari;

    rezervari_loop: LOOP
        FETCH rezervari INTO c_id, c_pret;
        IF done THEN
            LEAVE rezervari_loop;
        END IF;

        -- Логика модификации (например, увеличить цену на 10)
        UPDATE Rezervari SET pret = pret + 10 WHERE cod_rezervare = c_id;
        SET contor = contor + 1;
    END LOOP;

    CLOSE rezervari;

    SELECT contor AS total_modificate;
END$$

DELIMITER ;*/



/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES (101, '2025-06-01', 'Test Pasager 1'),
       (101, '2025-06-01', 'Test Pasager 2'),
       (101, '2025-06-01', 'Test Pasager 3');*/
/*       
INSERT INTO aeroporturi (cod, oras)
VALUES 
  (1, 'Chisinau'),
  (2, 'Bucuresti'),
  (3, 'Iasi');
*/




/*
INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES 
(101, '2025-06-01', 'Ion Ionescu'),
(101, '2025-06-01', 'Ana Popa'),
(101, '2025-06-01', 'Maria Luca');


INSERT INTO zboruri (punctplecare, punctdestinatie, ora_plecare, ora_sosire, cod)
VALUES (1, 2, '08:00:00', '10:00:00', 101);

CALL NrRezervariModificate(101, '2025-06-01');*/


/*SELECT * FROM Rezervari
WHERE zbor = 101 AND data = '2025-06-01';*/



-- проверка
/*SELECT * FROM Rezervari WHERE zbor = 101 AND data = '2025-06-01';*/


/*INSERT INTO zboruri_disponibile (zbor, data, numar_locuri_libere, pret)
VALUES (101, '2025-06-01', 5, 500);*/

/*INSERT INTO Rezervari (zbor, data, nume_pasager)
VALUES 
(101, '2025-06-01', 'Ion Ionescu'),
(101, '2025-06-01', 'Ana Popa');*/

/*CALL NrRezervariModificate(101, '2025-06-01');*/


-- 5
/*DELIMITER $$

CREATE PROCEDURE StatisticaZboruri(IN oras_destinatie VARCHAR(100), IN data_z DATE)
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE num_zboruri INT DEFAULT 0;
    DECLARE total_locuri INT DEFAULT 0;
    DECLARE z INT;
    DECLARE l INT;

    DECLARE zboruri CURSOR FOR
        SELECT zd.zbor, zd.numar_locuri_libere
        FROM Zboruri_disponibile zd
        JOIN Zboruri z ON zd.zbor = z.cod
        JOIN Aeroporturi a ON z.punctdestinatie = a.cod
        WHERE a.oras = oras_destinatie AND zd.data = data_z;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    OPEN zboruri;

    loop_zboruri: LOOP
        FETCH zboruri INTO z, l;
        IF done THEN
            LEAVE loop_zboruri;
        END IF;

        SET num_zboruri = num_zboruri + 1;
        SET total_locuri = total_locuri + l;
    END LOOP;

    CLOSE zboruri;

    SELECT num_zboruri AS total_zboruri, total_locuri AS total_locuri_libere;
END$$

DELIMITER ; */


-- INSERT INTO Aeroporturi (cod, oras) VALUES (5, 'Paris');
-- Допустим, вылет из Berlin (код 2), прилет в Paris (код 5)
/*INSERT INTO Zboruri (punctplecare, punctdestinatie, ora_plecare, ora_sosire, cod)
VALUES (2, 5, '08:00:00', '10:00:00', 1);

-- Доступный рейс на 15 июня
INSERT INTO Zboruri_disponibile VALUES (1, '2025-06-15', 100, 500.00);*/
 
 
/*CALL StatisticaZboruri('Paris', '2025-06-15');*/


