
-- Tabla principal de ventas
CREATE TABLE ventas (
    id SERIAL PRIMARY KEY,
    fecha DATE NOT NULL,
    cliente VARCHAR(100) NOT NULL,
    producto VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    cantidad INTEGER NOT NULL,
    precio_unitario NUMERIC(12,2) NOT NULL,
    region VARCHAR(50) NOT NULL,
    canal VARCHAR(50) NOT NULL,
    vendedor VARCHAR(100) NOT NULL
);

-- Datos de ejemplo: 400 ventas reproducibles
INSERT INTO ventas (
    fecha, cliente, producto, categoria,
    cantidad, precio_unitario, region, canal, vendedor
)
SELECT
    CURRENT_DATE - ((g * 7) % 365),
    'Cliente ' || (g % 60 + 1),
    (ARRAY[
        'Laptop', 'Monitor', 'Teclado',
        'Mouse', 'Tablet', 'Celular',
        'Audifonos', 'Impresora'
    ])[g % 8 + 1],
    (ARRAY[
        'Computadores', 'Accesorios',
        'Moviles', 'Perifericos'
    ])[g % 4 + 1],
    (g % 8) + 1,
    ROUND((100 + (g % 20) * 45.75)::NUMERIC, 2),
    (ARRAY[
        'Bogota', 'Medellin', 'Cali',
        'Barranquilla', 'Tunja'
    ])[g % 5 + 1],
    (ARRAY['Online', 'Tienda fisica', 'Distribuidor'])[g % 3 + 1],
    (ARRAY[
        'Ana Torres', 'Carlos Ruiz',
        'Laura Gomez', 'Andres Perez',
        'Maria Lopez'
    ])[g % 5 + 1]
FROM generate_series(1, 400) AS g;

-- Usuario exclusivo para el servidor MCP
CREATE ROLE mcp_reader
LOGIN
PASSWORD :'reader_password';

-- Permisos mínimos de lectura
GRANT CONNECT ON DATABASE ventas_db TO mcp_reader;
GRANT USAGE ON SCHEMA public TO mcp_reader;
GRANT SELECT ON TABLE ventas TO mcp_reader;

-- Mantener permisos de lectura para futuras tablas
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT SELECT ON TABLES TO mcp_reader;
