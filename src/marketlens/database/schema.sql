CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    upc VARCHAR(32) NOT NULL UNIQUE,
    title VARCHAR(500) NOT NULL,
    url VARCHAR(500) NOT NULL,
    description TEXT NOT NULL,
    category_id INT NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories (id)
);

CREATE TABLE IF NOT EXISTS scrape_runs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    started_at DATETIME NOT NULL UNIQUE,
    finished_at DATETIME NOT NULL,
    status VARCHAR(10) NOT NULL,
    pages INT NOT NULL,
    errors INT NOT NULL
);

CREATE TABLE IF NOT EXISTS price_snapshots (
    book_id INT NOT NULL,
    run_id INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    rating TINYINT NOT NULL,
    in_stock BOOLEAN NOT NULL,
    stock_count INT NOT NULL,
    review_count INT NOT NULL,
    PRIMARY KEY (book_id, run_id),
    FOREIGN KEY (book_id) REFERENCES books (id),
    FOREIGN KEY (run_id) REFERENCES scrape_runs (id)
);
