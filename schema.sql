-- Schema de base de datos para sistema de taller mecánico
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL,
    vehicle_info TEXT NOT NULL,
    service_type TEXT NOT NULL,
    appointment_date DATETIME NOT NULL,
    status TEXT NOT NULL DEFAULT 'scheduled',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    created_date DATETIME NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    FOREIGN KEY (appointment_id) REFERENCES appointments(id)
);

-- Insertar datos de prueba
INSERT OR IGNORE INTO clients (name, email, phone) VALUES
('Juan Pérez', 'juan.perez@email.com', '555-0001'),
('María González', 'maria.gonzalez@email.com', '555-0002'),
('Carlos Rodríguez', 'carlos.rodriguez@email.com', '555-0003');