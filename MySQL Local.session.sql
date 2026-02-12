CREATE DATABASE banca_asistent;
USE banca_asistent;

CREATE TABLE Conturi (
    id INT PRIMARY KEY,
    sold DECIMAL(10,2),
    moneda VARCHAR(10)
);

INSERT INTO Conturi VALUES (1, 5000.00, 'RON');

CREATE TABLE Imprumuturi (
    id_imprumut INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    tip_imprumut VARCHAR(50),
    suma DECIMAL(10,2),
    dobanda DECIMAL(5,2),
    statut VARCHAR(20)
);

INSERT INTO Imprumuturi (id_cont, tip_imprumut, suma, dobanda, statut) 
VALUES (1, 'Credit de nevoi personale', 10000.00, 5.5, 'activ');

CREATE TABLE Tranzactii (
    id_tranzactie INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    suma DECIMAL(10,2),
    tip_tranzactie VARCHAR(50),
    data_tranzactie DATE
);

INSERT INTO Tranzactii (id_cont, suma, tip_tranzactie, data_tranzactie) VALUES
(1, 150.00, 'depunere', '2025-04-01'),
(1, 75.00, 'plata', '2025-04-02');

CREATE TABLE PlatiProgramate (
    id_plata INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    suma DECIMAL(10,2),
    data_plata DATE,
    descriere VARCHAR(100),
    statut VARCHAR(20)
);

INSERT INTO PlatiProgramate (id_cont, suma, data_plata, descriere, statut) 
VALUES (1, 200.00, '2025-05-10', 'Rata lunara credit', 'programata');

CREATE TABLE Dobanzi (
    id_dobanda INT AUTO_INCREMENT PRIMARY KEY,
    tip_cont VARCHAR(50),
    dobanda DECIMAL(5,2)
);

INSERT INTO Dobanzi (tip_cont, dobanda) VALUES
('Economii', 2.5);

CREATE TABLE CarduriCredit (
    id_card INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    tip_card VARCHAR(50),
    numar_card VARCHAR(16),
    data_expirare DATE,
    statut VARCHAR(20)
);

INSERT INTO CarduriCredit (id_cont, tip_card, numar_card, data_expirare, statut) VALUES
(1, 'Visa', '1234567890123456', '2027-12-31', 'activ');

CREATE TABLE ExtrasCont (
    id_extras INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    data_extras DATE,
    suma_restanta DECIMAL(10,2)
);

INSERT INTO ExtrasCont (id_cont, data_extras, suma_restanta) 
VALUES (1, '2025-04-20', 500.00);

CREATE TABLE Economii (
    id_economii INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    sold DECIMAL(10,2),
    moneda VARCHAR(10)
);

INSERT INTO Economii (id_cont, sold, moneda) 
VALUES (1, 3000.00, 'RON');

CREATE TABLE Investitii (
    id_investitie INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    tip_investitie VARCHAR(50),
    valoare_curenta DECIMAL(10,2)
);

INSERT INTO Investitii (id_cont, tip_investitie, valoare_curenta) 
VALUES (1, 'Fond mutual', 4500.00);

CREATE TABLE Asigurari (
    id_asigurare INT AUTO_INCREMENT PRIMARY KEY,
    id_cont INT,
    tip_polita VARCHAR(50),
    suma_acoperita DECIMAL(10,2),
    data_expirare DATE
);

INSERT INTO Asigurari (id_cont, tip_polita, suma_acoperita, data_expirare) 
VALUES (1, 'Asigurare de viata', 100000.00, '2030-12-31');

CREATE TABLE utilizatori (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    parola_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
 
CREATE TABLE Conversatii (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    intrebare TEXT,
    raspuns TEXT,
    data TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Utilizatori(id_utilizator)
);
 

 ALTER TABLE Tranzactii
ADD COLUMN user_id INT,
ADD CONSTRAINT fk_tranzactii_user
    FOREIGN KEY (user_id) REFERENCES Utilizatori(id)
    ON DELETE CASCADE;
ALTER TABLE Conturi
ADD COLUMN user_id INT,
ADD CONSTRAINT fk_conturi_user
    FOREIGN KEY (user_id) REFERENCES Utilizatori(id)
    ON DELETE CASCADE;
ALTER TABLE Imprumuturi
ADD COLUMN user_id INT,
ADD CONSTRAINT fk_imprumuturi_user
    FOREIGN KEY (user_id) REFERENCES Utilizatori(id)
    ON DELETE CASCADE;


DELETE FROM Conturi WHERE id = 1;
INSERT INTO Conturi (id, sold, moneda, user_id) VALUES (1, 5000.00, 'RON', 1);