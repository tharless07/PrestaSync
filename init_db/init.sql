CREATE TABLE IF NOT EXISTS productos (
    id TEXT PRIMARY KEY,
    name TEXT,
    price NUMERIC,
    stock INTEGER,
    active BOOLEAN,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sync_logs (
    id SERIAL PRIMARY KEY,
    productos_procesados INTEGER,
    productos_actualizados INTEGER,
    productos_agotados INTEGER,
    status TEXT,
    error TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);