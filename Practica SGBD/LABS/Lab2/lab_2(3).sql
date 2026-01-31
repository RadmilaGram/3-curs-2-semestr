-- CREATE DATABASE SGBD_LAB2_FUNCTII;
-- CREATE TABLE Articole (idarticol INT PRIMARY KEY, denarticol VARCHAR(100));
-- CREATE TABLE Universitate(iduniversitate INT PRIMARY KEY, denuniversitate VARCHAR(25));
/*
CREATE TABLE Cercetatori(
    idcercetator INT PRIMARY KEY, 
    numecercetator VARCHAR(50) NOT NULL, 
    iduniversitate INT, 
    FOREIGN KEY (iduniversitate) REFERENCES Universitate(iduniversitate) 
    ON UPDATE CASCADE
    ON DELETE NO ACTION
);
*/
/*
CREATE TABLE autori(
    idcercetator INT, 
    idarticol INT, 
    PRIMARY KEY(idcercetator, idarticol),
    FOREIGN KEY (idcercetator) REFERENCES Cercetatori(idcercetator),
    FOREIGN KEY (idarticol) REFERENCES Articole(idarticol)
);
*/
-- INSERT INTO Articole VALUES (1, 'Artcol1'), (2, 'Artcol2'), (3, 'Artcol3'), (4, 'Artcol4'), (5, 'Artcol5');
-- INSERT INTO Universitate VALUES (1, 'USARB'), (2, 'USM'), (3, 'ASEM'), (4, 'UTM'), (5, 'ULIM');
-- INSERT INTO Cercetatori VALUES (1, 'Dodu Petru', 1), (2, 'Lungu Vasile', 2), (3, 'Vrabie Marina', 3), (4, 'Gram Radmila', 4);
-- INSERT INTO autori VALUES (1,1), (2,2), (3,3), (4,4);
-- DELETE FROM autori WHERE idcercetator = 4 AND idarticol = 4;

-- 4. 1.Создайте процедуру, которая принимает ID исследователя в качестве параметра и возвращает список его статей в алфавитном порядке.

/*DELIMITER $$
CREATE PROCEDURE proc1(IN p_idcer INT)
BEGIN
    SELECT a.denarticol
    FROM articole a
    INNER JOIN autori au
        ON a.idarticol = au.idarticol
    WHERE au.idcercetator = p_idcer
    ORDER BY a.denarticol;
END $$
DELIMITER ;
*/
-- CALL proc1(4);
-- 2. Создайте процедуру, которая принимает ID университета в качестве параметра и возвращает список исследователей вместе с их статьями, работающих в данном университете. Если у исследователя нет статей, он не должен появляться в списке.
/*DELIMITER $$
CREATE PROCEDURE proc2(IN p_idcer INT)
BEGIN
    SELECT c.numecercetator, a.denarticol
    FROM cercetatori c
    INNER JOIN autori au ON c.idcercetator = au.idcercetator
    INNER JOIN articole a ON a.idarticol = au.idarticol
    WHERE c.idcercetator = p_idcer
    ORDER BY a.denarticol;
END $$
DELIMITER ;
*/
-- CALL proc2(1);
-- 3. Создайте процедуру, которая принимает ID университета и возвращает список исследователей вместе с их статьями, работающих в данном университете. Если у исследователя нет статей, он все равно должен появляться в списке, но в колонке названия статьи должно быть указано NULL.
/*DELIMITER $$
CREATE PROCEDURE proc_3(IN uni_id INT)
BEGIN
    SELECT c.idcercetator, c.numecercetator, a.idarticol, ar.denarticol
    FROM cercetatori c
    LEFT JOIN autori a ON c.idcercetator = a.idcercetator
    LEFT JOIN articole ar ON a.idarticol = ar.idarticol
    WHERE c.iduniversitate = uni_id;
END $$
DELIMITER ;
*/
-- CALL proc_3(4);

-- 4. Создайте процедуру, которая определяет для каждого исследователя общий рейтинг и рейтинг в университете. Общий рейтинг определяется по формуле (количество статей исследователя / общее количество статей) * 100 Рейтинг в университете определяется по формуле: (количество статей исследователя / общее количество статей в университете) * 100
/*DELIMITER $$
CREATE PROCEDURE proc_4()
BEGIN
    -- Определяем общее количество статей
    DECLARE total_articles INT;
    SELECT COUNT(*) INTO total_articles FROM articole;
    -- Выводим результаты
    SELECT 
        c.idcercetator,
        c.numecercetator,
        c.iduniversitate,
        u.denuniversitate,
        COUNT(a.idarticol) AS num_articles,
        (COUNT(a.idarticol) / total_articles) * 100 AS general_rating,
        (COUNT(a.idarticol) / (
            SELECT COUNT(a2.idarticol)
            FROM cercetatori c2
            LEFT JOIN autori a2 ON c2.idcercetator = a2.idcercetator
            WHERE c2.iduniversitate = c.iduniversitate
        )) * 100 AS university_rating
    FROM cercetatori c
    LEFT JOIN autori a ON c.idcercetator = a.idcercetator
    LEFT JOIN Universitate u ON c.iduniversitate = u.iduniversitate
    GROUP BY c.idcercetator, c.numecercetator, c.iduniversitate, u.denuniversitate;
END $$
DELIMITER ;
*/
-- CALL proc_4();
-- 5. Добавьте в таблицу Исследователи новый атрибут – Квалификация. Создайте процедуру, которая заполняет значения для атрибута Квалификация следующим образом: «отлично» – если количество статей больше 25; «хорошо» – если количество статей в диапазоне 15–25; «удовлетворительно» – если количество статей в диапазоне 5–15; «неудовлетворительно» – если количество статей меньше 5
-- Добавляем атрибут Квалификация в таблицу cercetatori

-- ALTER TABLE cercetatori ADD COLUMN calificare VARCHAR(20);
/*DELIMITER $$

CREATE PROCEDURE proc_5()
BEGIN
    -- Устанавливаем начальные значения, если у кого-то NULL
    UPDATE cercetatori SET calificare = 'неудовлетворительно';

    -- Обновляем квалификацию на основе количества статей
    UPDATE cercetatori c
    JOIN (
        SELECT idcercetator, COALESCE(COUNT(idarticol), 0) AS num_articles
        FROM autori
        GROUP BY idcercetator
    ) a ON c.idcercetator = a.idcercetator
    SET c.calificare = 
        CASE 
            WHEN a.num_articles > 25 THEN 'отлично'
            WHEN a.num_articles BETWEEN 15 AND 25 THEN 'хорошо'
            WHEN a.num_articles BETWEEN 5 AND 14 THEN 'удовлетворительно'
            ELSE 'неудовлетворительно'
        END;
END $$

DELIMITER ;
*/
-- CALL proc_5();
-- SELECT idcercetator, numecercetator, calificare FROM cercetatori;

-- 6. Создайте процедуру, которая проверяет возможность удаления исследователя: Если исследователь существует и у него нет связанных статей, операция удаления допустима и возвращает true. В противном случае выводится персонализированное сообщение об ошибке.
/*
DELIMITER $$
CREATE PROCEDURE proc_6(IN researcher_id INT, OUT can_delete BOOLEAN)
BEGIN
    DECLARE researcher_exists INT;
    DECLARE articles_count INT;
    DECLARE error_message VARCHAR(255);
    -- Проверяем, существует ли исследователь
    SELECT COUNT(*) INTO researcher_exists 
    FROM cercetatori 
    WHERE idcercetator = researcher_id;
    IF researcher_exists = 0 THEN
        SET error_message = CONCAT('Исследователь с ID ', researcher_id, ' не найден.');
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = error_message;
    ELSE
        -- Проверяем, есть ли у него статьи
        SELECT COUNT(*) INTO articles_count 
        FROM autori 
        WHERE idcercetator = researcher_id;
        IF articles_count = 0 THEN
            SET can_delete = TRUE;  -- Можно удалить
        ELSE
            SET error_message = CONCAT('Удаление невозможно: у исследователя ', researcher_id, ' есть статьи.');
            SIGNAL SQLSTATE '45000' 
            SET MESSAGE_TEXT = error_message;
        END IF;
    END IF;
END $$
DELIMITER ;
*/
-- Проверка, можно ли удалить исследователя (без удаления):
/*CALL proc_6(3, @can_delete);
SELECT @can_delete;*/

-- Пример удаления исследователя 
/*CALL proc_6(4, @can_delete);
IF @can_delete THEN
    DELETE FROM cercetatori WHERE idcercetator = 4;
END IF;
*/






-- 7.
/*
CREATE FUNCTION func1 (p_idc INT)
RETURNS VARCHAR(50)  -- Изменен размер VARCHAR для надежности
DETERMINISTIC
BEGIN
    DECLARE univ VARCHAR(50);  
    -- Выбираем название университета в переменную univ
    SELECT u.denuniversitate
    INTO univ
    FROM universitate AS u
    INNER JOIN cercetatori AS c 
        ON u.iduniversitate = c.iduniversitate  -- Исправлено ошибку в JOIN
    WHERE c.idcercetator = p_idc
    LIMIT 1;  -- Ограничение, если вдруг несколько записей

    RETURN univ;
END $$
DELIMITER ;
*/
-- SELECT func1(1);

-- 8. Создайте функцию, которая возвращает по заданному ID исследователя его квалификацию.
/*
DELIMITER $$
CREATE FUNCTION func2(researcher_id INT) 
RETURNS VARCHAR(20)
DETERMINISTIC
BEGIN
    DECLARE qualification VARCHAR(20);
    -- Получаем квалификацию исследователя
    SELECT calificare INTO qualification
    FROM cercetatori
    WHERE idcercetator = researcher_id;
    -- Возвращаем квалификацию (или NULL, если исследователь не найден)
    RETURN qualification;
END $$sgbd_lab_1
DELIMITER ;
*/
-- SELECT func2(1); -- Вернёт квалификацию исследователя с ID = 1

-- 9. Создайте функцию, которая возвращает по заданному названию университета количество исследователей, работающих в данном университете.
/*
DELIMITER $$
CREATE FUNCTION func3(university_name VARCHAR(50)) 
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE researcher_count INT;
    -- Подсчитываем количество исследователей в заданном университете
    SELECT COUNT(*) INTO researcher_count
    FROM cercetatori c
    JOIN Universitate u ON c.iduniversitate = u.iduniversitate
    WHERE u.denuniversitate = university_name;
    -- Возвращаем количество исследователей
    RETURN researcher_count;
END $$
DELIMITER ;
*/
-- SELECT func3('USARB'); -- Вернёт количество исследователей, работающих в университете UPB

-- 10. Создайте функцию, которая возвращает по заданному ID университета количество статей, написанных сотрудниками данного университета.
/*
DELIMITER $$
CREATE FUNCTION func4(university_id INT) 
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE article_count INT;
    -- Подсчитываем количество статей, написанных исследователями данного университета
    SELECT COUNT(a.idarticol) INTO article_count
    FROM cercetatori c
    LEFT JOIN autori a ON c.idcercetator = a.idcercetator
    WHERE c.iduniversitate = university_id;
    -- Возвращаем количество статей
    RETURN article_count;
END $$
DELIMITER ;
*/
-- SELECT func4(1); -- Вернёт количество статей, написанных сотрудниками университета с ID = 1

-- 11. Создайте функцию, которая возвращает по имени исследователя количество написанных им статей.
/*
DELIMITER $$
CREATE FUNCTION func5(researcher_name VARCHAR(50)) 
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE article_count INT;
    -- Подсчитываем количество статей, написанных данным исследователем
    SELECT COUNT(a.idarticol) INTO article_count
    FROM cercetatori c
    LEFT JOIN autori a ON c.idcercetator = a.idcercetator
    WHERE c.numecercetator = researcher_name;
    -- Возвращаем количество статей
    RETURN article_count;
END $$
DELIMITER ;
*/

-- SELECT func5('Dodu Petru'); -- Вернёт количество статей, написанных Ion Popescu

-- 12. Создайте функцию, которая возвращает True или False в зависимости от того, работает ли исследователь (по имени и фамилии) в заданном университете (ID университета передается в качестве параметра).
/*
DELIMITER $$
CREATE FUNCTION func6(researcher_name VARCHAR(50), university_id INT) 
RETURNS BOOLEAN
DETERMINISTIC
BEGIN
    DECLARE researcher_exists INT;
    -- Проверяем, есть ли исследователь с таким именем в указанном университете
    SELECT COUNT(*) INTO researcher_exists
    FROM cercetatori
    WHERE numecercetator = researcher_name AND iduniversitate = university_id;
    -- Возвращаем TRUE, если найден хотя бы один такой исследователь, иначе FALSE
    RETURN researcher_exists > 0;
END $$
DELIMITER ;
*/
-- SELECT func6('Dodu Petru', 1); -- Проверяет, работает ли в университете с ID = 1


































