-- Demo schema and fictitious data (executed once, on first start of an empty volume)
CREATE TABLE ambulances (
    id         SERIAL PRIMARY KEY,
    code       TEXT NOT NULL UNIQUE,
    city       TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'available'
               CHECK (status IN ('available', 'dispatched', 'offline')),
    latitude   DOUBLE PRECISION NOT NULL,
    longitude  DOUBLE PRECISION NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_ambulances_city_status ON ambulances (city, status);

INSERT INTO ambulances (code, city, status, latitude, longitude) VALUES
    ('AMB-TUN-001', 'Tunis',      'available',  36.8065, 10.1815),
    ('AMB-TUN-002', 'Tunis',      'dispatched', 36.8190, 10.1658),
    ('AMB-SFX-001', 'Sfax',       'available',  34.7406, 10.7603),
    ('AMB-SOU-001', 'Sousse',     'offline',    35.8256, 10.6369),
    ('AMB-CAS-001', 'Casablanca', 'available',  33.5731, -7.5898),
    ('AMB-LYO-001', 'Lyon',       'dispatched', 45.7640,  4.8357);
