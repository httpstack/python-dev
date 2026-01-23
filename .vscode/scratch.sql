CREATE DATABASE httpstack;
CREATE USER "pycgi"@"localhost" IDENTIFIED BY "bf6912";
GRANT ALL ON *.* TO 'pycgi'@'localhost';
GRANT CREATE ON *.* TO 'pycgi'@'localhost';
