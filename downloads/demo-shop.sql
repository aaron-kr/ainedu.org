-- Reference solution: made-up shop database (demo exam for sql_grade.py)
-- 문제 1
CREATE DATABASE shop_db;
USE shop_db;
CREATE TABLE product (
  product_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(30) NOT NULL UNIQUE,
  price INT NOT NULL DEFAULT 0
);
-- 문제 2
INSERT INTO product (name, price) VALUES ('pencil', 500), ('notebook', 1500), ('eraser', 700), ('marker', 2000);
SELECT * FROM product;
-- 문제 3
SELECT name, price FROM product WHERE price >= 1000 ORDER BY price DESC;
-- 문제 4
UPDATE product SET price = 600 WHERE product_id = 1;
-- 문제 5
CREATE VIEW v_cheap AS SELECT name, price FROM product WHERE price < 1000;
SELECT * FROM v_cheap;
