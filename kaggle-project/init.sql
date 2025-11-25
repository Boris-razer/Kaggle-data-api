CREATE TABLE IF NOT EXISTS kaggle_data (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    age INTEGER,
    email VARCHAR(255),
    city VARCHAR(100),
    salary DECIMAL(10,2)
);