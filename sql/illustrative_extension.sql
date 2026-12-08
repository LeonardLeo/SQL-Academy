-- Illustrative categories and shipping methods: absent from the original schema.
CREATE TABLE product_categories(product_id INTEGER PRIMARY KEY REFERENCES products(product_id),category TEXT NOT NULL);
INSERT INTO product_categories VALUES (1,'Phones'),(2,'Phones'),(3,'Tablets'),(4,'Computers'),(5,'Computers'),(6,'Gaming'),(7,'Gaming'),(8,'Gaming'),(9,'Smart home'),(10,'Smart home'),(11,'Televisions'),(12,'Televisions'),(13,'Audio'),(14,'Audio'),(15,'Audio');
CREATE TABLE shipping(sale_id INTEGER PRIMARY KEY REFERENCES sales(sale_id),method TEXT NOT NULL);
INSERT INTO shipping SELECT sale_id,CASE sale_id%3 WHEN 0 THEN 'Collection' WHEN 1 THEN 'Standard' ELSE 'Express' END FROM sales;
