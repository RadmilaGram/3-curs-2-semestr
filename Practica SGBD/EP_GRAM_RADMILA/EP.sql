/*CREATE TABLE Persoane (
  idPersoana INT PRIMARY KEY,
  nume VARCHAR(50),
  prenume VARCHAR(50),
  mama INT,
  tata INT
);

INSERT INTO Persoane (idPersoana, nume, prenume, mama, tata) VALUES
(1, 'Popa', 'Alla', NULL, NULL),
(2, 'Mihalache', 'Maria', NULL, NULL),
(3, 'Chistol', 'Ina', NULL, NULL),
(4, 'Chistol', 'Sergiu', 3, NULL),
(5, 'Mihalache', 'Ion', 2, NULL),
(6, 'Chistol', 'Marius', 3, 4),
(7, 'Băbuță', 'Angela', NULL, NULL),
(8, 'Dodu', 'Camil', NULL, NULL),
(9, 'Chistol', 'Emilia', 3, 4),
(10, 'Mihalache', 'Sorin', 2, 5),
(11, 'Dosoftei', 'Sorina', 2, 6),
(12, 'Dodu', 'Sergiu', NULL, 17),
(13, 'Dodu', 'Dorian', 12, 8),
(14, 'Băbuță', 'Vasile', NULL, NULL),
(15, 'Drăgan', 'Andrei', 7, 14),
(16, 'Fistic', 'Vadim', 9, 17),
(17, 'Băbuță', 'Sofia', NULL, NULL),
(18, 'Drăgan', 'Laurențiu', 7, 14);*/
-- 1. Вывести для каждой персоны true, если известны оба родителя, иначе -false:
/*SELECT 
  idPersoana,
  nume,
  prenume,
  CASE 
    WHEN mama IS NOT NULL AND tata IS NOT NULL THEN TRUE
    ELSE FALSE
  END AS are_ambii_parinti
FROM Persoane;*/
-- 2 
/*DELIMITER //

CREATE FUNCTION SuntFrati(id1 INT, id2 INT) RETURNS BOOLEAN
DETERMINISTIC
BEGIN
  DECLARE m1, m2, t1, t2 INT;
  SELECT mama, tata INTO m1, t1 FROM Persoane WHERE idPersoana = id1;
  SELECT mama, tata INTO m2, t2 FROM Persoane WHERE idPersoana = id2;
  
  RETURN (m1 IS NOT NULL AND m1 = m2) OR (t1 IS NOT NULL AND t1 = t2);
END;
//

DELIMITER ;*/
-- SELECT SuntFrati(1, 2);
/*SELECT nume, prenume
FROM Persoane
WHERE SuntFrati(idPersoana, 5);*/
-- 3.
/*DELIMITER //

CREATE FUNCTION NumarCasnicii() RETURNS INT
DETERMINISTIC
BEGIN
  RETURN (
    SELECT COUNT(DISTINCT CONCAT(mama, '-', tata))
    FROM Persoane
    WHERE mama IS NOT NULL AND tata IS NOT NULL
  );
END;
//

DELIMITER ;*/
-- SELECT NumarCasnicii();
-- 4. 
/*DELIMITER $$

CREATE PROCEDURE AfiseazaBunici(id INT)
BEGIN
  DECLARE mama_id INT;
  DECLARE tata_id INT;
  DECLARE bunica_mama_id INT;
  DECLARE bunica_tata_id INT;

  SELECT mama, tata INTO mama_id, tata_id FROM Persoane WHERE idPersoana = id;
  
  SELECT mama INTO bunica_mama_id FROM Persoane WHERE idPersoana = mama_id;
  SELECT mama INTO bunica_tata_id FROM Persoane WHERE idPersoana = tata_id;

  SELECT nume, prenume FROM Persoane WHERE idPersoana IN (bunica_mama_id, bunica_tata_id);
END;
$$
DELIMITER ;*/ 

-- CALL AfiseazaBunici(6);

-- 5
/*DELIMITER $$

CREATE PROCEDURE VerificaRudenie(IN id1 INT, IN id2 INT, OUT tip INT)
BEGIN
  DECLARE m1, m2, t1, t2 INT;
  SET tip = 0;

  SELECT mama, tata INTO m1, t1 FROM Persoane WHERE idPersoana = id1;
  SELECT mama, tata INTO m2, t2 FROM Persoane WHERE idPersoana = id2;

  IF m1 IS NOT NULL AND m1 = m2 THEN
    SET tip = tip + 1;
  END IF;
  IF t1 IS NOT NULL AND t1 = t2 THEN
    SET tip = tip + 1;
  END IF;
END;
$$

DELIMITER ;*/

CALL VerificaRudenie(6, 9, @tip);
SELECT @tip;`ep-psgbd``ep-psgbd`hr

