/*CREATE TABLE Articole (idarticol INT PRIMARY KEY, denarticol VARCHAR(100));
CREATE TABLE Universitate(iduniversitate INT PRIMARY KEY, denuniversitate VARCHAR(25));
CREATE TABLE Cercetatori(
    idcercetator INT PRIMARY KEY, 
    numecercetator VARCHAR(50) NOT NULL, 
    iduniversitate INT, 
    FOREIGN KEY (iduniversitate) REFERENCES Universitate(iduniversitate) 
    ON UPDATE CASCADE
    ON DELETE NO ACTION
);
CREATE TABLE autori(
    idcercetator INT, 
    idarticol INT, 
    PRIMARY KEY(idcercetator, idarticol),
    FOREIGN KEY (idcercetator) REFERENCES Cercetatori(idcercetator),
    FOREIGN KEY (idarticol) REFERENCES Articole(idarticol)
);*/
/*INSERT INTO Articole VALUES (1, 'Artcol1'), (2, 'Artcol2'), (3, 'Artcol3'), (4, 'Artcol4'), (5, 'Artcol5');
INSERT INTO Universitate VALUES (1, 'USARB'), (2, 'USM'), (3, 'ASEM'), (4, 'UTM'), (5, 'ULIM');
INSERT INTO Cercetatori VALUES (1, 'Dodu Petru', 1), (2, 'Lungu Vasile', 2), (3, 'Vrabie Marina', 3), (4, 'Ombun Bogdan', 4);
INSERT INTO autori VALUES (1,1), (2,2), (3,3);*/
/*INSERT INTO autori (idcercetator, idarticol) VALUES 
(1, 4), 
(1, 3); -- Теперь у него будет как минимум 3 статьи.
*/
-- a. Создайте копию таблицы Cercetatori. Удалите записи, для которых код университета равен 1. Выведите на экран количество удалённых записей.
-- Создание копии таблицы Cercetatori
-- CREATE TABLE Cercetatori_Copy AS SELECT * FROM Cercetatori;

-- Удаление записей, где iduniversitate = 1
-- DELETE FROM Cercetatori_Copy WHERE iduniversitate = 1;

-- Вывод количества удалённых записей
-- SELECT FOUND_ROWS();
-- DROP TABLE Cercetatori_Copy;

-- b.Используя курсоры, отобразите имя исследователя и название университета, у которых есть как минимум две статьи. С помощью другого курсора выведите список исследователей, у которых есть только одна статья. Для каждого списка определите заголовок. Между результатами курсоров проведите линию.
/*DELIMITER $$
CREATE PROCEDURE ShowResearcherArticles()
BEGIN
    DECLARE done INT DEFAULT 0;
    DECLARE researcher_name VARCHAR(50);
    DECLARE university_name VARCHAR(25);
    DECLARE article_count INT;
    -- Курсор для исследователей с >= 2 статьями
    DECLARE cur1 CURSOR FOR 
    SELECT c.numecercetator, u.denuniversitate, COUNT(a.idarticol) 
    FROM Cercetatori c
    JOIN Universitate u ON c.iduniversitate = u.iduniversitate
    JOIN autori a ON c.idcercetator = a.idcercetator
    GROUP BY c.idcercetator
    HAVING COUNT(a.idarticol) >= 2;
    -- Курсор для исследователей с одной статьей
    DECLARE cur2 CURSOR FOR 
    SELECT c.numecercetator, u.denuniversitate, COUNT(a.idarticol) 
    FROM Cercetatori c
    JOIN Universitate u ON c.iduniversitate = u.iduniversitate
    JOIN autori a ON c.idcercetator = a.idcercetator
    GROUP BY c.idcercetator
    HAVING COUNT(a.idarticol) = 1;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;
    -- Вывод исследователей с >= 2 статьями
    SELECT 'Исследователи с 2 и более статьями:' AS Заголовок;
    OPEN cur1;
    read_loop1: LOOP
        FETCH cur1 INTO researcher_name, university_name, article_count;
        IF done THEN 
            LEAVE read_loop1;
        END IF;
        SELECT researcher_name AS 'Имя', university_name AS 'Университет', article_count AS 'Количество статей';
    END LOOP;
    CLOSE cur1;
    -- Разделительная линия
    SELECT '--------------------' AS Разделитель;
    -- Вывод исследователей с 1 статьей
    SET done = 0;
    SELECT 'Исследователи с одной статьей:' AS Заголовок;
    OPEN cur2;
    read_loop2: LOOP
        FETCH cur2 INTO researcher_name, university_name, article_count;
        IF done THEN 
            LEAVE read_loop2;
        END IF;
        SELECT researcher_name AS 'Имя', university_name AS 'Университет', article_count AS 'Количество статей';
    END LOOP;
    CLOSE cur2;
END $$
DELIMITER ;*/
-- Вызов процедуры:
-- CALL ShowResearcherArticles();

-- c.c.	Используя курсор, который сохраняет значения в три разные переменные, выведите сообщение с именами первых трёх исследователей, отсортированных в алфавитном порядке по фамилии. Формат сообщения:(первое имя = ..., второе имя = ..., третье имя = ...).
-- Создание хранимой процедуры:
/*DELIMITER $$
CREATE PROCEDURE ShowTopThreeResearchers()
BEGIN
    DECLARE done INT DEFAULT 0;
    DECLARE name1 VARCHAR(50);
    DECLARE name2 VARCHAR(50);
    DECLARE name3 VARCHAR(50);
    DECLARE counter INT DEFAULT 0;
    DECLARE researcher_name VARCHAR(50);
    -- Курсор выбирает исследователей, отсортированных по фамилии (первая часть имени до пробела)
    DECLARE cur CURSOR FOR 
    SELECT numecercetator 
    FROM Cercetatori 
    ORDER BY SUBSTRING_INDEX(numecercetator, ' ', -1) ASC 
    LIMIT 3;
    -- Обработчик окончания курсора
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;
    -- Открываем курсор
    OPEN cur;
    -- Читаем имена в переменные
    read_loop: LOOP
        FETCH cur INTO researcher_name;
        IF done THEN 
            LEAVE read_loop;
        END IF;
        SET counter = counter + 1;
        IF counter = 1 THEN
            SET name1 = researcher_name;
        ELSEIF counter = 2 THEN
            SET name2 = researcher_name;
        ELSEIF counter = 3 THEN
            SET name3 = researcher_name;
            LEAVE read_loop; -- После 3-х записей выходим из цикла
        END IF;
    END LOOP;
    -- Закрываем курсор
    CLOSE cur;
    -- Выводим сообщение с именами
    SELECT CONCAT('Первое имя = ', COALESCE(name1, 'нет данных'), 
                  ', второе имя = ', COALESCE(name2, 'нет данных'), 
                  ', третье имя = ', COALESCE(name3, 'нет данных')) AS Сообщение;
END $$
DELIMITER ;*/
-- Проверка:
-- CALL ShowTopThreeResearchers();

-- d. Для таблицы emp, не изменяя её содержимое, используйте курсор, чтобы отобразить имя сотрудника.
/*CREATE TABLE emp (
    empno INT PRIMARY KEY,
    ename VARCHAR(50),
    job VARCHAR(50),
    mgr INT,
    hiredate DATE,
    sal DECIMAL(10,2),
    comm DECIMAL(10,2),
    deptno INT
);*/
/*INSERT INTO emp (empno, ename, job, mgr, hiredate, sal, comm, deptno) VALUES
(1, 'Smith', 'Clerk', 7902, '1980-12-17', 800, NULL, 20),
(2, 'Allen', 'Salesman', 7698, '1981-02-20', 1600, 300, 30),
(3, 'Ward', 'Salesman', 7698, '1981-02-22', 1250, 500, 30),
(4, 'Jones', 'Manager', 7839, '1981-04-02', 2975, NULL, 20),
(5, 'Martin', 'Salesman', 7698, '1981-09-28', 1250, 1400, 30);*/

-- Создание хранимой процедуры:
/*DELIMITER $$
CREATE PROCEDURE ShowEmployeeNames()
BEGIN
    -- Объявление переменных
    DECLARE done INT DEFAULT 0;
    DECLARE employee_name VARCHAR(50);
    DECLARE all_names TEXT DEFAULT '';
    -- Объявление курсора (ДОЛЖНО идти перед обработчиком!)
    DECLARE cur CURSOR FOR 
    SELECT ename FROM emp;
    -- Объявление обработчика (ДОЛЖНО идти после курсора!)
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;
    -- Открываем курсор
    OPEN cur;
    read_loop: LOOP
        FETCH cur INTO employee_name;
        IF done THEN 
            LEAVE read_loop;
        END IF;
        -- Добавляем имя в список, разделяя запятыми
        SET all_names = CONCAT(all_names, employee_name, ', ');
    END LOOP;
    -- Закрываем курсор
    CLOSE cur;
    -- Убираем последнюю запятую и пробел
    SET all_names = TRIM(TRAILING ', ' FROM all_names);
    -- Выводим одним запросом
    SELECT all_names AS 'Имена сотрудников';
END $$
DELIMITER ;
*/
-- Проврека:
-- CALL ShowEmployeeNames();


-- e.	Используя курсор, отобразите для каждого исследователя количество написанных им статей в формате: Фамилия – Dodu, Имя – Petru, статьи – 1.
/*DELIMITER $$
CREATE PROCEDURE ShowResearcherArticlesCount()
BEGIN
    DECLARE done INT DEFAULT 0;
    DECLARE researcher_name VARCHAR(50);
    DECLARE first_name VARCHAR(25);
    DECLARE last_name VARCHAR(25);
    DECLARE article_count INT;
    DECLARE result TEXT DEFAULT '';
    -- Курсор выбирает исследователей и количество их статей
    DECLARE cur CURSOR FOR 
    SELECT c.numecercetator, 
           COUNT(a.idarticol) AS numar_articole
    FROM Cercetatori c
    LEFT JOIN autori a ON c.idcercetator = a.idcercetator
    GROUP BY c.idcercetator;
    -- Обработчик окончания данных в курсоре
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;
    -- Открываем курсор
    OPEN cur;
    read_loop: LOOP
        FETCH cur INTO researcher_name, article_count;
        IF done THEN 
            LEAVE read_loop;
        END IF;
        -- Разделяем фамилию и имя (считаем, что они разделены пробелом)
        SET first_name = SUBSTRING_INDEX(researcher_name, ' ', 1);
        SET last_name = SUBSTRING_INDEX(researcher_name, ' ', -1);
        -- Добавляем строку в переменную `result`
        SET result = CONCAT(result, 'Фамилия – ', last_name, ', Имя – ', first_name, ', статьи – ', article_count, '\n');
    END LOOP;
    -- Закрываем курсор
    CLOSE cur;
    -- Выводим результат одной строкой
    SELECT result AS 'Исследователи и их статьи';
END $$
DELIMITER ;*/
-- Проверка:
-- CALL ShowResearcherArticlesCount();

-- f.	Используя курсор, отобразите для каждой статьи её авторов в формате:Название статьи – Articol1, авторы – Dodu Petru.
/*
DELIMITER $$
CREATE PROCEDURE ShowArticleAuthors()
BEGIN
    DECLARE done INT DEFAULT 0;
    DECLARE article_title VARCHAR(100);
    DECLARE article_id INT;
    DECLARE researcher_name VARCHAR(50);
    DECLARE authors_list TEXT DEFAULT '';
    DECLARE result TEXT DEFAULT '';
    -- Курсор для статей
    DECLARE cur_articles CURSOR FOR 
    SELECT idarticol, denarticol FROM Articole;
    -- Курсор для авторов (будет переоткрываться)
    DECLARE cur_authors CURSOR FOR 
    SELECT c.numecercetator
    FROM autori a
    JOIN Cercetatori c ON a.idcercetator = c.idcercetator
    WHERE a.idarticol = article_id;
    -- Обработчик окончания данных (ОДИН для обоих курсоров)
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;
    -- Открываем курсор статей
    OPEN cur_articles;
    read_articles: LOOP
        SET done = 0;
        FETCH cur_articles INTO article_id, article_title;
        IF done THEN 
            LEAVE read_articles;
        END IF;
        -- Сбрасываем список авторов
        SET authors_list = '';
        -- Открываем курсор авторов
        SET done = 0;
        OPEN cur_authors;
        read_authors: LOOP
            FETCH cur_authors INTO researcher_name;
            IF done THEN 
                LEAVE read_authors;
            END IF;
            -- Добавляем автора в список
            IF authors_list = '' THEN
                SET authors_list = researcher_name;
            ELSE
                SET authors_list = CONCAT(authors_list, ', ', researcher_name);
            END IF;
        END LOOP;
        -- Закрываем курсор авторов
        CLOSE cur_authors;
        -- Добавляем строку в общий результат
        SET result = CONCAT(result, 'Название статьи – ', article_title, ', авторы – ', authors_list, '\n');
    END LOOP;
    -- Закрываем курсор статей
    CLOSE cur_articles;
    -- Выводим итоговый результат
    SELECT result AS 'Статьи и их авторы';
END $$
DELIMITER ;
*/
-- CALL ShowArticleAuthors();









