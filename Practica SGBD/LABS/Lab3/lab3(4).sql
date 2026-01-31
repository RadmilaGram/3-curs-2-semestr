/*CREATE TABLE Persoane (
    idPersoana INT PRIMARY KEY,
    Numele VARCHAR(50),
    Vârsta INT
);

INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES
(1, 'Elvi', 19),
(2, 'Farouk', 19),
(3, 'S`sgdb_lab3(4)_declansatoare`am', 19),
(4, 'Tiavy', 19), 
(5, 'Nadia', 14),
(6, 'Chris', 12),
(7, 'Kris', 10),
(8, 'Bethany', 16),
(9, 'Louis', 17),
(10, 'Austin', 22),
(11, 'Gabriel', 21),
(12, 'Jessica', 20),
(13, 'John', 16),
(14, 'Alfred', 19),
(15, 'Samantha', 17),
(16, 'Craig', 17);

CREATE TABLE Amici (
    Idpersoana1 INT,
    Idpersoana2 INT,
    PRIMARY KEY (Idpersoana1, Idpersoana2),
    FOREIGN KEY (Idpersoana1) REFERENCES Persoane(idPersoana),
    FOREIGN KEY (Idpersoana2) REFERENCES Persoane(idPersoana)
);

INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES
(1, 2),
(1, 3),
(2, 4),
(2, 6),
(3, 9),
(4, 9),
(7, 5),
(5, 8),
(6, 10),
(13, 6),
(7, 6),
(8, 7),
(9, 11),
(12, 9),
(10, 15),
(12, 11),
(12, 15),
(13, 16),
(15, 13),
(16, 14);

CREATE TABLE Rude (
    Idpersoana1 INT,
    Idpersoana2 INT,
    PRIMARY KEY (Idpersoana1, Idpersoana2),
    FOREIGN KEY (Idpersoana1) REFERENCES Persoane(idPersoana),
    FOREIGN KEY (Idpersoana2) REFERENCES Persoane(idPersoana)
);

INSERT INTO Rude (Idpersoana1, Idpersoana2) VALUES
(4, 6),
(2, 4),
(9, 7),
(7, 8),
(11, 9),
(13, 10),
(14, 5),
(12, 13);
*/

-- 3.1. Создать триггер, который после добавления человека в таблицу Persoane автоматически создаст связь дружбы между этим человеком и пользователем Elvia. Проверить работу триггера, добавив человека в таблицу Persoane. Каков эффект триггера?
/*
DELIMITER $$
CREATE TRIGGER after_insert_persoane
AFTER INSERT ON Persoane
FOR EACH ROW
BEGIN
    -- Добавляем связь дружбы между новым человеком и Elvi (idPersoana = 1)
    INSERT INTO Amici (Idpersoana1, Idpersoana2)
    VALUES (1, NEW.idPersoana);
END;
$$
DELIMITER ;
*/
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (17, 'Alex', 18);
-- SELECT * FROM Amici WHERE Idpersoana1 = 1 OR Idpersoana2 = 1;

-- DROP TRIGGER IF EXISTS after_insert_persoane;

-- 3.2. Создать триггер, который перед добавлением человека в таблицу Persoane проверяет, существует ли уже такой человек. Если человек с таким же именем уже есть в таблице, должно появляться сообщение об ошибке «Внимание! Такой человек уже существует!». Проверить работу триггера, добавляя человека с уже существующим именем и с новым именем. Каков эффект триггера?
/*DELIMITER $$
CREATE TRIGGER before_insert_persoane
BEFORE INSERT ON Persoane
FOR EACH ROW
BEGIN
    DECLARE count_existing INT;
    -- Проверяем, есть ли уже человек с таким же именем
    SELECT COUNT(*) INTO count_existing
    FROM Persoane
    WHERE Numele = NEW.Numele;
    -- Если существует, выбрасываем ошибку
    IF count_existing > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Внимание! Такой человек уже существует!';
    END IF;
END;
$$
DELIMITER ;
*/
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (18, 'Elvi', 25);
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (19, 'Michael', 30);
-- SELECT * FROM Persoane WHERE Numele = 'Michael';

-- Создать триггер, который после добавления пары людей в таблицу Rude автоматически создаст связь дружбы между ними. Если вставить пару (x, y) в Rude, в Amici также добавится эта же пара (x, y). Если эта пара уже существует, должно появляться сообщение об ошибке. Проверить работу триггера.
/*
DELIMITER $$
CREATE TRIGGER before_insert_rude
BEFORE INSERT ON Rude
FOR EACH ROW
BEGIN
    DECLARE count_existing INT;
    -- Проверяем, существует ли уже такая запись
    SELECT COUNT(*) INTO count_existing
    FROM Rude
    WHERE (Idpersoana1 = NEW.Idpersoana1 AND Idpersoana2 = NEW.Idpersoana2)
       OR (Idpersoana1 = NEW.Idpersoana2 AND Idpersoana2 = NEW.Idpersoana1);
    -- Если запись уже есть, выбрасываем ошибку
    IF count_existing > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ошибка: такая связь уже существует!';
    END IF;
END $$
DELIMITER ;
*/

-- DROP TRIGGER IF EXISTS after_insert_rude;

-- Проверка работы триггера
-- INSERT INTO Rude (Idpersoana1, Idpersoana2) VALUES (5, 10);
-- SELECT * FROM Amici WHERE Idpersoana1 = 5 OR Idpersoana2 = 5;
-- Добавляем ту же запись еще раз
-- INSERT INTO Rude (Idpersoana1, Idpersoana2) VALUES (5, 10);


-- 3.4. Создать триггер, который удалит связь дружбы между двумя людьми, если удаляется связь родства между ними. Если пары (x, y) больше нет в таблице Rude, то она автоматически удаляется из таблицы Amici. Продемонстрировать работу триггера.
/*
DELIMITER $$
CREATE TRIGGER after_delete_rude
AFTER DELETE ON Rude
FOR EACH ROW
BEGIN
    -- Удаляем дружбу, если больше нет связи родства
    DELETE FROM Amici 
    WHERE (Idpersoana1 = OLD.Idpersoana1 AND Idpersoana2 = OLD.Idpersoana2)
       OR (Idpersoana1 = OLD.Idpersoana2 AND Idpersoana2 = OLD.Idpersoana1);
END;
$$
DELIMITER ;
*/
-- Проверка работы триггеры:
-- Добавляем новую пару в rude и amici для проверки.
-- INSERT INTO Rude (Idpersoana1, Idpersoana2) VALUES (7, 10);
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (7, 10);
-- SELECT * FROM Rude WHERE Idpersoana1 = 5 OR Idpersoana2 = 5;
-- SELECT * FROM Amici WHERE Idpersoana1 = 5 OR Idpersoana2 = 5;
-- Удаляем связь родства
-- DELETE FROM Rude WHERE Idpersoana1 = 5 AND Idpersoana2 = 10;
-- Проверяем, что дружбы больше нет:
-- SELECT * FROM Amici WHERE Idpersoana1 = 5 OR Idpersoana2 = 5;

-- 3.5.Создать триггер, который удалит все ссылки на человека в таблицах Rude и Amici, когда этот человек удаляется из таблицы Persoane. Продемонстрировать работу триггера.
-- DROP TRIGGER IF EXISTS after_delete_persoane;
/*DELIMITER $$
CREATE TRIGGER after_delete_persoane
AFTER DELETE ON Persoane
FOR EACH ROW
BEGIN
    -- Удаляем все связи в таблице Rude, где человек встречается как Idpersoana1 или Idpersoana2
    DELETE FROM Rude 
    WHERE Idpersoana1 = OLD.idPersoana OR Idpersoana2 = OLD.idPersoana;
    -- Удаляем все связи в таблице Amici, где человек встречается как Idpersoana1 или Idpersoana2
    DELETE FROM Amici 
    WHERE Idpersoana1 = OLD.idPersoana OR Idpersoana2 = OLD.idPersoana;
END;
$$
DELIMITER ;
*/
-- Добавим нового человека 
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (21, 'Mich', 30);
-- Свяжем его с другими людьми
-- INSERT INTO Rude (Idpersoana1, Idpersoana2) VALUES (21, 5);
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (21, 10);
-- Проверяем, что связи есть
-- SELECT * FROM Rude WHERE Idpersoana1 = 21 OR Idpersoana2 = 21;
-- SELECT * FROM Amici WHERE Idpersoana1 = 21 OR Idpersoana2 = 21;
-- Удаляем человека 
-- DELETE FROM Persoane WHERE idPersoana = 21;
--  Проверяем, что связей больше нет
-- SELECT * FROM Rude WHERE Idpersoana1 = 21 OR Idpersoana2 = 21;
-- SELECT * FROM Amici WHERE Idpersoana1 = 21 OR Idpersoana2 = 21;

-- 3.6 Для этого задания удалить внешние ключи из таблицы Amici. Создать триггер, который заменит функциональность удалённых внешних ключей. Если в Amici добавляется пара людей (x, y), триггер должен проверять, существуют ли эти люди в таблице Persoane. Если хотя бы один человек отсутствует, должно появляться сообщение об ошибке. Продемонстрировать ситуации, в которых триггер срабатывает.
-- Сначала удалим внешние кличи из amici
/*ALTER TABLE Amici 
DROP FOREIGN KEY amici_ibfk_1, 
DROP FOREIGN KEY amici_ibfk_2;
*/
/*
DELIMITER $$
CREATE TRIGGER before_insert_amici
BEFORE INSERT ON Amici
FOR EACH ROW
BEGIN
    DECLARE count1 INT;
    DECLARE count2 INT;
    -- Проверяем, существует ли Idpersoana1 в Persoane
    SELECT COUNT(*) INTO count1 FROM Persoane WHERE idPersoana = NEW.Idpersoana1;
    -- Проверяем, существует ли Idpersoana2 в Persoane
    SELECT COUNT(*) INTO count2 FROM Persoane WHERE idPersoana = NEW.Idpersoana2;
    -- Если хотя бы один человек отсутствует, вызываем ошибку
    IF count1 = 0 OR count2 = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ошибка: один или оба человека отсутствуют в таблице Persoane!';
    END IF;
END;
$$
DELIMITER ;
*/
-- Проверка работы триггера
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (22, 'Alice', 25);
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (23, 'Bob', 27);
-- Добавляем людей в amici
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (22, 23);
-- Проверка добавления человека, которого нет 
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (22, 99);
-- Добавление двух отсутствующих людей
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (100, 101);


-- 3.7. Создать триггер, который реализует каскадное обновление данных. Если изменяется idPersoana в таблице Persoane, изменения должны автоматически отражаться в Amici. Проверить работу триггера.
/*
DELIMITER $$
CREATE TRIGGER after_update_persoane
AFTER UPDATE ON Persoane
FOR EACH ROW
BEGIN
    -- Обновляем Idpersoana1 в Amici, если изменился idPersoana
    UPDATE Amici
    SET Idpersoana1 = NEW.idPersoana
    WHERE Idpersoana1 = OLD.idPersoana;
    -- Обновляем Idpersoana2 в Amici, если изменился idPersoana
    UPDATE Amici
    SET Idpersoana2 = NEW.idPersoana
    WHERE Idpersoana2 = OLD.idPersoana;
END;
$$
DELIMITER ;
*/
-- Проверка работы триггера. Добавляем человека:
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (30, 'Eve', 28);
--  Добавляем связи
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (30, 5);
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (10, 30);
--  Обновление idPersoana
-- UPDATE Persoane SET idPersoana = 50 WHERE idPersoana = 30;
--  Проверка изменения
-- SELECT * FROM Amici WHERE Idpersoana1 = 50 OR Idpersoana2 = 50;

-- 3.8. Создать триггер, который реализует каскадное удаление данных. Если человек удаляется из таблицы Persoane, его связи в Amici также должны автоматически удаляться. Проверить работу триггера.
/*
DELIMITER $$
CREATE TRIGGER after_delete_persoane1
AFTER DELETE ON Persoane
FOR EACH ROW
BEGIN
    -- Удаляем все связи в Amici, если человек удалён из Persoane
    DELETE FROM Amici 
    WHERE Idpersoana1 = OLD.idPersoana OR Idpersoana2 = OLD.idPersoana;
END;
$$
DELIMITER ;
*/
-- Проверка работы триггера. Добавляем нового человека:
-- INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES (40, 'David', 26);
-- Добавляем связи
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (40, 5);
-- INSERT INTO Amici (Idpersoana1, Idpersoana2) VALUES (10, 40);
-- SELECT * FROM Amici WHERE Idpersoana1 = 40 OR Idpersoana2 = 40;
-- Удаление человека:
-- DELETE FROM Persoane WHERE idPersoana = 40;
-- Проверка, что связей больше нет
-- SELECT * FROM Amici WHERE Idpersoana1 = 40 OR Idpersoana2 = 40;














