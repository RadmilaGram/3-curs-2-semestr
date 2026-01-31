`ep-psgbd`/*
CREATE TABLE Persoane (
    idPersoana INT PRIMARY KEY,
    Numele VARCHAR(50),
    Vârsta INT
);

INSERT INTO Persoane (idPersoana, Numele, Vârsta) VALUES
(1, 'Elvi', 19),
(2, 'Farouk', 19),
(3, 'Sam', 19),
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
*/

/*CREATE TABLE Amici (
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
(16, 14);*/

/*CREATE TABLE Rude (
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

-- 3.
-- 1. Список друзей Elvirei.
/*
SELECT p.Numele 
FROM Persoane p
JOIN Amici a ON p.idPersoana = a.Idpersoana2
WHERE a.Idpersoana1 = (SELECT idPersoana FROM Persoane WHERE Numele = 'Elvi')
UNION
SELECT p.Numele 
FROM Persoane p
JOIN Amici a ON p.idPersoana = a.Idpersoana1
WHERE a.Idpersoana2 = (SELECT idPersoana FROM Persoane WHERE Numele = 'Elvi');
*/

-- 2. Список людей, у которых есть друзья младше их.
/*
SELECT DISTINCT p1.Numele 
FROM Persoane p1
JOIN Amici a ON p1.idPersoana = a.Idpersoana1
JOIN Persoane p2 ON a.Idpersoana2 = p2.idPersoana
WHERE p1.Vârsta > p2.Vârsta;
*/

-- 3. Список имен друзей одного возраста, отсортированных по возрасту и имени.
/*
SELECT DISTINCT p1.Numele AS Prieten1, p2.Numele AS Prieten2, p1.Vârsta
FROM Persoane p1
JOIN Amici a ON p1.idPersoana = a.Idpersoana1
JOIN Persoane p2 ON a.Idpersoana2 = p2.idPersoana
WHERE p1.Vârsta = p2.Vârsta
ORDER BY p1.Vârsta, p1.Numele, p2.Numele;
*/
-- 4. Люди, у которых есть хотя бы два члена семьи.
/*
SELECT p.Numele AS Persoana, 
       GROUP_CONCAT(p2.Numele SEPARATOR ', ') AS MembriFamilie, 
       COUNT(r.Idpersoana2) AS NumarRude
FROM Persoane p
JOIN Rude r ON p.idPersoana = r.Idpersoana1 OR p.idPersoana = r.Idpersoana2
JOIN Persoane p2 ON (r.Idpersoana1 = p2.idPersoana OR r.Idpersoana2 = p2.idPersoana) AND p.idPersoana <> p2.idPersoana
GROUP BY p.Numele
HAVING COUNT(r.Idpersoana2) >= 2;
*/
-- 5. Люди, у которых нет семьи.
/*
SELECT p.Numele 
FROM Persoane p
LEFT JOIN Rude r ON p.idPersoana = r.Idpersoana1 OR p.idPersoana = r.Idpersoana2
WHERE r.Idpersoana1 IS NULL;
*/

-- 6. Друзья вместе с членами семьи, которые не являются друзьями.
/*SELECT DISTINCT p1.Numele AS Prieten, p2.Numele AS MembruFamiliei
FROM Amici a
JOIN Persoane p1 ON p1.idPersoana = a.Idpersoana1
JOIN Rude r ON a.Idpersoana1 = r.Idpersoana1
JOIN Persoane p2 ON p2.idPersoana = r.Idpersoana2
WHERE NOT EXISTS (
    SELECT 1 FROM Amici 
    WHERE (Amici.Idpersoana1 = r.Idpersoana2 AND Amici.Idpersoana2 = a.Idpersoana1)
       OR (Amici.Idpersoana2 = r.Idpersoana2 AND Amici.Idpersoana1 = a.Idpersoana1)
);
*/
/*
-- 7. Разница между общим числом людей и совершеннолетними.
SELECT COUNT(*) - COUNT(CASE WHEN Vârsta >= 18 THEN 1 END) AS Diferenta
FROM Persoane;
*/

-- 8. Люди, у которых есть хотя бы один друг и хотя бы один член семьи.
/*SELECT DISTINCT p.Numele
FROM Persoane p
JOIN Amici a ON p.idPersoana = a.Idpersoana1 OR p.idPersoana = a.Idpersoana2
JOIN Rude r ON p.idPersoana = r.Idpersoana1 OR p.idPersoana = r.Idpersoana2;
*/

-- 9. Среднее количество друзей на человека.
/*SELECT AVG(FriendCount) AS MediePrieteni
FROM (
    SELECT idPersoana, COUNT(*) AS FriendCount
    FROM (
        SELECT Idpersoana1 AS idPersoana FROM Amici
        UNION ALL
        SELECT Idpersoana2 AS idPersoana FROM Amici
    ) AS AllFriends
    GROUP BY idPersoana
) AS FriendCounts;
*/

-- 10. Количество людей, которые являются друзьями или друзьями друзей Tiffany.
/*WITH FriendsOfTiavy AS (
    -- Находим всех прямых друзей Tiavy
    SELECT Idpersoana2 AS Friend 
    FROM amici 
    WHERE Idpersoana1 = (SELECT idPersoana FROM Persoane WHERE Numele = 'Tiavy')

    UNION

    SELECT Idpersoana1 
    FROM amici 
    WHERE Idpersoana2 = (SELECT idPersoana FROM Persoane WHERE Numele = 'Tiavy')
),
FriendsOfFriends AS (
    -- Находим друзей друзей Tiavy (Исключаем её друзей и саму Tiavy)
    SELECT DISTINCT Idpersoana2 
    FROM amici 
    WHERE Idpersoana1 IN (SELECT Friend FROM FriendsOfTiavy) 
    AND Idpersoana2 NOT IN (SELECT Friend FROM FriendsOfTiavy)
    AND Idpersoana2 != (SELECT idPersoana FROM Persoane WHERE Numele = 'Tiavy')

    UNION

    SELECT DISTINCT Idpersoana1 
    FROM amici 
    WHERE Idpersoana2 IN (SELECT Friend FROM FriendsOfTiavy) 
    AND Idpersoana1 NOT IN (SELECT Friend FROM FriendsOfTiavy)
    AND Idpersoana1 != (SELECT idPersoana FROM Persoane WHERE Numele = 'Tiavy')
)
-- Вывод количества друзей, их имен, друзей друзей и суммированного количества
SELECT 
    (SELECT COUNT(*) FROM FriendsOfTiavy) AS Количество_друзей,
    (SELECT GROUP_CONCAT(DISTINCT p1.Numele SEPARATOR ', ') 
     FROM FriendsOfTiavy 
     JOIN Persoane p1 ON FriendsOfTiavy.Friend = p1.idPersoana) AS Имена_друзей,
     
    (SELECT COUNT(*) FROM FriendsOfFriends) AS Количество_друзей_друзей,
    (SELECT GROUP_CONCAT(DISTINCT p2.Numele SEPARATOR ', ') 
     FROM FriendsOfFriends 
     JOIN Persoane p2 ON FriendsOfFriends.Idpersoana2 = p2.idPersoana) AS Имена_друзей_друзей,

    -- Суммарное количество друзей и друзей друзей
    ((SELECT COUNT(*) FROM FriendsOfTiavy) + (SELECT COUNT(*) FROM FriendsOfFriends)) AS Всего_знакомых;
*/

-- 11. Люди именем и возрастом с наибольшим числом друзей.
/*
SELECT p.Numele, p.Vârsta, COUNT(DISTINCT CASE 
    WHEN a.Idpersoana1 = p.idPersoana THEN a.Idpersoana2
    ELSE a.Idpersoana1 
END) AS NumPrieteni
FROM Persoane p
JOIN (SELECT DISTINCT Idpersoana1, Idpersoana2 FROM Amici) a 
    ON p.idPersoana = a.Idpersoana1 OR p.idPersoana = a.Idpersoana2
GROUP BY p.idPersoana
ORDER BY NumPrieteni DESC
LIMIT 1;
*/

-- 12. Для каждого человека перечислите членов его семьи. Если A является членом семьи B и C является членом семьи B, то C должен появиться в списке членов семьи A.
/*WITH DirectRelations AS (
    -- Прямые семейные связи (A ↔ B)
    SELECT Idpersoana1 AS Person, Idpersoana2 AS Relative FROM Rude
    UNION
    SELECT Idpersoana2 AS Person, Idpersoana1 AS Relative FROM Rude
),
ExtendedRelations AS (
    -- Найти родственников родственников (C связан с B, который связан с A)
    SELECT d1.Person, d2.Relative AS ExtendedRelative
    FROM DirectRelations d1
    JOIN DirectRelations d2 ON d1.Relative = d2.Person
    WHERE d2.Relative != d1.Person -- Исключаем саму персону
)
SELECT 
    p1.Numele AS Person, 
    GROUP_CONCAT(DISTINCT p2.Numele SEPARATOR ', ') AS Relatives,
    GROUP_CONCAT(DISTINCT p3.Numele SEPARATOR ', ') AS Extended_Relatives
FROM Persoane p1
LEFT JOIN DirectRelations d ON p1.idPersoana = d.Person
LEFT JOIN Persoane p2 ON d.Relative = p2.idPersoana
LEFT JOIN ExtendedRelations er ON p1.idPersoana = er.Person
LEFT JOIN Persoane p3 ON er.ExtendedRelative = p3.idPersoana
WHERE p1.idPersoana IN (SELECT DISTINCT Idpersoana1 FROM Rude UNION SELECT DISTINCT Idpersoana2 FROM Rude)
GROUP BY p1.Numele
ORDER BY p1.Numele;
*/

-- 13. Список трёх разных людей с разным возрастом, так, чтобы:Первый был самым старшим;Второй был моложе первого;Третий был самым молодым
/*SELECT 
    p1.Numele AS Oldest, p1.idPersoana, 
    p2.Numele AS Middle, p2.idPersoana, 
    p3.Numele AS Youngest, p3.idPersoana
FROM Persoane p1
JOIN Persoane p2 ON p1.Vârsta > p2.Vârsta
JOIN Persoane p3 ON p2.Vârsta > p3.Vârsta
WHERE p3.Vârsta = (SELECT MIN(Vârsta) FROM Persoane) 
ORDER BY p1.Vârsta DESC, p2.Vârsta DESC
LIMIT 1;
*/

-- 14. Люди, у которых есть родственники, но нет друзей.

/*SELECT DISTINCT p.Numele
FROM Persoane p
JOIN Rude r ON p.idPersoana = r.Idpersoana1 OR p.idPersoana = r.Idpersoana2
LEFT JOIN Amici a ON p.idPersoana = a.Idpersoana1 OR p.idPersoana = a.Idpersoana2
WHERE a.Idpersoana1 IS NULL;*/
