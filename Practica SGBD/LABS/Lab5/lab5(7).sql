/*CREATE TABLE FILM (
    idFilm INT PRIMARY KEY AUTO_INCREMENT,
    titlu VARCHAR(255) NOT NULL,
    regizor VARCHAR(255) NOT NULL,
    anul INT NOT NULL
);

CREATE TABLE ACTOR (
    idActor INT PRIMARY KEY AUTO_INCREMENT,
    nume VARCHAR(255) NOT NULL
);

CREATE TABLE FILMOGRAPHIE (
    idActor INT,
    idFilm INT,
    rolu VARCHAR(255) NOT NULL,
    salariu DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (idActor, idFilm),
    FOREIGN KEY (idActor) REFERENCES ACTOR(idActor) ON DELETE CASCADE,
    FOREIGN KEY (idFilm) REFERENCES FILM(idFilm) ON DELETE CASCADE
);*/
-- Вставка данных в таблицу FILM
/*INSERT INTO FILM (idFilm, titlu, regizor, anul) VALUES
(1, 'Les evades', 'Darabont', 1994),
(2, 'Rango', 'Verbinski', 2015),
(3, 'Le parrain', 'Coppola', 1972),
(4, 'Le parrain 2', 'Coppola', 1974),
(5, 'Chocolat', 'Hallstrom', 2013),
(6, 'Scarface', 'De Palma', 1983),
(7, 'Lodyssee de Pi', 'Ang Lee', 2011);

-- Вставка данных в таблицу ACTOR
INSERT INTO ACTOR (idActor, nume) VALUES
(1, 'Johnny Depp'),
(2, 'Al Pacino'),
(3, 'Suraj Sharma'),
(4, 'Brad Pitt'),
(5, 'Edward Norton');

-- Вставка данных в таблицу FILMOGRAPHIE
INSERT INTO FILMOGRAPHIE (idActor, idFilm, rolu, salariu) VALUES
(1, 5, 'Roux', 5000),
(1, 7, 'Rango', 10000),
(2, 2, 'Michael Corleone', 10000),
(2, 3, 'Michael Corleone', 20000),
(2, 6, 'Tony Montana', 15000),
(3, 4, 'Pi', 20000);*/
/*CREATE TABLE emp_copy (
    idEmp INT PRIMARY KEY AUTO_INCREMENT,
    nume VARCHAR(255) NOT NULL,
    functie VARCHAR(255),
    salariu DECIMAL(10,2),
    data_angajare DATE
);*/
-- DELETE FROM emp_copy;

-- 2. a.	Список фильмов, в которых играет Suraj Sharma, отсортированный по названию фильма.
/*SELECT f.titlu AS Название_фильма, f.regizor AS Режиссер, f.anul AS Год
FROM FILM f
JOIN FILMOGRAPHIE fg ON f.idFilm = fg.idFilm
JOIN ACTOR a ON fg.idActor = a.idActor
WHERE a.nume = 'Suraj Sharma'
ORDER BY f.titlu;*/

-- 2. b.	Список фильмов, которые были сняты до 2000 года и режиссированы Coppola.
/*SELECT titlu, regizor, anul
FROM FILM
WHERE anul < 2000 AND regizor = 'Coppola';*/

-- 2. c.	Список фильмов и зарплатного бюджета для каждого из них, отсортированный по убыванию общей суммы.
/*SELECT f.titlu AS Название_фильма, SUM(fg.salariu) AS Зарплатный_бюджет
FROM FILM f
JOIN FILMOGRAPHIE fg ON f.idFilm = fg.idFilm
GROUP BY f.idFilm, f.titlu
ORDER BY Зарплатный_бюджет DESC;*/

-- 2. d.	Список самых высокооплачиваемых актёров.
/*SELECT a.nume AS Актер, SUM(fg.salariu) AS Общий_заработок
FROM ACTOR a
JOIN FILMOGRAPHIE fg ON a.idActor = fg.idActor
GROUP BY a.idActor, a.nume
HAVING SUM(fg.salariu) = (
    SELECT MAX(Общий_заработок)
    FROM (
        SELECT SUM(fg.salariu) AS Общий_заработок
        FROM FILMOGRAPHIE fg
        GROUP BY fg.idActor
    ) AS зарплаты
);*/

-- 2. e.	Для каждого актёра вывести его имя и количество фильмов, в которых он участвовал(без повторов). 
/*SELECT a.nume AS Актер, COUNT(DISTINCT fg.idFilm) AS Количество_фильмов
FROM ACTOR a
JOIN FILMOGRAPHIE fg ON a.idActor = fg.idActor
GROUP BY a.idActor, a.nume;*/

-- 2. f.	Пары актёров, которые снимались в одном и том же фильме (без повторов).
/*SELECT a1.nume AS Актер_1, a2.nume AS Актер_2, f.titlu AS Фильм
FROM FILMOGRAPHIE fg1
JOIN FILMOGRAPHIE fg2 ON fg1.idFilm = fg2.idFilm AND fg1.idActor < fg2.idActor
JOIN ACTOR a1 ON fg1.idActor = a1.idActor
JOIN ACTOR a2 ON fg2.idActor = a2.idActor
JOIN FILM f ON fg1.idFilm = f.idFilm
ORDER BY f.titlu;*/

-- 2. g.	Список актёров и фильмов, отсортированный по убыванию года производства.
/*SELECT a.nume AS Актер, f.titlu AS Фильм, f.anul AS Год
FROM ACTOR a
JOIN FILMOGRAPHIE fg ON a.idActor = fg.idActor
JOIN FILM f ON fg.idFilm = f.idFilm
ORDER BY f.anul DESC;*/

-- 3.	Определить поля, которые необходимо индексировать для оптимизации запросов из пункта 2. Указать: таблицу(таблицы); поля; тип индексирования; способ сортировки и другие параметры.
-- Создание индекса, для лучшей сортировки фильмов по убыванию года
-- CREATE INDEX idx_film_anul ON FILM(anul DESC);
-- Оптимизируем поиск актёров по имени (nume):
-- CREATE INDEX idx_actor_nume ON ACTOR(nume);
-- Индексы для оптимизации соединения (JOIN) между FILMOGRAPHIE, FILM и ACTOR
-- CREATE INDEX idx_filmographie_idFilm ON FILMOGRAPHIE(idFilm);
-- CREATE INDEX idx_filmographie_idActor ON FILMOGRAPHIE(idActor);
-- Композитный индекс для ускорения поиска актёров по фильму
-- CREATE INDEX idx_filmographie_actor_film ON FILMOGRAPHIE(idActor, idFilm);


-- 4.	Создать необходимые индексы для оптимизации предложенных запросов.
-- DROP INDEX idx_film_regizor_anul ON FILM;
-- DROP INDEX idx_filmographie_idFilm_salariu ON FILMOGRAPHIE;
-- DROP INDEX idx_filmographie_idActor_salariu ON FILMOGRAPHIE;
-- DROP INDEX idx_filmographie_idActor_idFilm ON FILMOGRAPHIE;
-- DROP INDEX idx_filmographie_idFilm_idActor ON FILMOGRAPHIE;
-- DROP INDEX idx_film_anul ON FILM;
-- 1. Оптимизация запроса (a): Список фильмов с участием Suraj Sharma, отсортированный по названию фильма
/*CREATE INDEX idx_actor_nume ON ACTOR(nume);
CREATE INDEX idx_film_titlu ON FILM(titlu);
CREATE INDEX idx_filmographie_idActor ON FILMOGRAPHIE(idActor);*/

/*-- 2. Оптимизация запроса (b): Фильмы Coppola, снятые до 2000 года
CREATE INDEX idx_film_regizor_anul ON FILM(regizor, anul);
*/
-- 3. Оптимизация запроса (c): Зарплатный бюджет фильмов, отсортированный по убыванию
-- CREATE INDEX idx_filmographie_idFilm_salariu ON FILMOGRAPHIE(idFilm, salariu);

-- 4. Оптимизация запроса (d): Самые высокооплачиваемые актёры
-- CREATE INDEX idx_filmographie_idActor_salariu ON FILMOGRAPHIE(idActor, salariu);

-- 5. Оптимизация запроса (e): Количество фильмов у каждого актёра
-- CREATE INDEX idx_filmographie_idActor_idFilm ON FILMOGRAPHIE(idActor, idFilm);

-- 6. Оптимизация запроса (f): Пары актёров, снимавшихся в одном фильме (без повторов)
-- CREATE INDEX idx_filmographie_idFilm_idActor ON FILMOGRAPHIE(idFilm, idActor);

-- 7. Оптимизация запроса (g): Список актёров и фильмов, отсортированный по убыванию года выпуска
-- CREATE INDEX idx_film_anul ON FILM(anul DESC);

-- 5. Повторно выполнить запросы из пункта 2, чтобы проверить, улучшилась ли их производительность.
-- (a) Список фильмов с участием Suraj Sharma
/*EXPLAIN 
SELECT f.titlu AS Название_фильма, f.regizor AS Режиссер, f.anul AS Год
FROM FILM f
JOIN FILMOGRAPHIE fg ON f.idFilm = fg.idFilm
JOIN ACTOR a ON fg.idActor = a.idActor
WHERE a.nume = 'Suraj Sharma'
ORDER BY f.titlu;*/

-- (b) Фильмы Coppola, снятые до 2000 года
/*EXPLAIN 
SELECT titlu, regizor, anul
FROM FILM
WHERE anul < 2000 AND regizor = 'Coppola';*/

-- (c) Зарплатный бюджет фильмов
/*EXPLAIN 
SELECT f.titlu AS Фильм, SUM(fg.salariu) AS Зарплатный_бюджет
FROM FILM f
JOIN FILMOGRAPHIE fg ON f.idFilm = fg.idFilm
GROUP BY f.idFilm
ORDER BY Зарплатный_бюджет DESC;*/

-- (d) Самые высокооплачиваемые актёры
/*EXPLAIN 
SELECT a.nume AS Актер, SUM(fg.salariu) AS Общий_заработок
FROM ACTOR a
JOIN FILMOGRAPHIE fg ON a.idActor = fg.idActor
GROUP BY a.idActor
HAVING SUM(fg.salariu) = (
    SELECT MAX(Общий_заработок)
    FROM (
        SELECT SUM(fg.salariu) AS Общий_заработок
        FROM FILMOGRAPHIE
        GROUP BY idActor
    ) AS зарплаты
);*/

-- (e) Количество фильмов для каждого актёра (без повторов)
/*EXPLAIN 
SELECT a.nume AS Актер, COUNT(DISTINCT fg.idFilm) AS Количество_фильмов
FROM ACTOR a
JOIN FILMOGRAPHIE fg ON a.idActor = fg.idActor
GROUP BY a.idActor, a.nume;*/

-- (f) Пары актёров, которые снимались в одном фильме (без повторов)
/*EXPLAIN 
SELECT a1.nume AS Актер_1, a2.nume AS Актер_2, f.titlu AS Фильм
FROM FILMOGRAPHIE fg1
JOIN FILMOGRAPHIE fg2 ON fg1.idFilm = fg2.idFilm AND fg1.idActor < fg2.idActor
JOIN ACTOR a1 ON fg1.idActor = a1.idActor
JOIN ACTOR a2 ON fg2.idActor = a2.idActor
JOIN FILM f ON fg1.idFilm = f.idFilm
ORDER BY f.titlu;*/

-- (g) Список актёров и фильмов, отсортированный по убыванию года производства
/*EXPLAIN 
SELECT a.nume AS Актер, f.titlu AS Фильм, f.anul AS Год
FROM ACTOR a
JOIN FILMOGRAPHIE fg ON a.idActor = fg.idActor
JOIN FILM f ON fg.idFilm = f.idFilm
ORDER BY f.anul DESC;*/


-- 7.	Предложить альтернативные формулировки запросов, позволяющие оптимизировать выполнение без использования индексов (предложить варианты хотя бы для двух запросов).
-- Оригинальный запрос:
/*SELECT a.nume AS Актер, COUNT(DISTINCT fg.idFilm) AS Количество_фильмов
FROM ACTOR a
JOIN FILMOGRAPHIE fg ON a.idActor = fg.idActor
GROUP BY a.idActor, a.nume;
-- Проблемы без индексов: JOIN с FILMOGRAPHIE выполняет полный скан таблицы (ALL). Фильтрация DISTINCT увеличивает нагрузку.
-- Оптимизированный вариант без индексов:
SELECT a.nume AS Актер, COUNT(*) AS Количество_фильмов
FROM ACTOR a
JOIN (SELECT idActor, COUNT(*) AS total FROM FILMOGRAPHIE GROUP BY idActor) fg
ON a.idActor = fg.idActor
GROUP BY a.nume;*/

-- Запрос (f): Пары актёров, снимавшихся в одном фильме (без повторов)
-- Оригинальный запрос:
/*SELECT a1.nume AS Актер_1, a2.nume AS Актер_2, f.titlu AS Фильм
FROM FILMOGRAPHIE fg1
JOIN FILMOGRAPHIE fg2 ON fg1.idFilm = fg2.idFilm AND fg1.idActor < fg2.idActor
JOIN ACTOR a1 ON fg1.idActor = a1.idActor
JOIN ACTOR a2 ON fg2.idActor = a2.idActor
JOIN FILM f ON fg1.idFilm = f.idFilm
ORDER BY f.titlu;*/
-- Проблемы без индексов:

-- Оптимизированный вариант без индексов:
/*SELECT fg1.idFilm, fg1.idActor, fg2.idActor
FROM FILMOGRAPHIE fg1
JOIN FILMOGRAPHIE fg2 ON fg1.idFilm = fg2.idFilm;*/






