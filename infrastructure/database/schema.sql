CREATE TABLE IF NOT EXISTS friends (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nickname TEXT NOT NULL UNIQUE,
    emotional_support INTEGER NOT NULL
        CHECK (emotional_support BETWEEN 1 AND 5),
    trust INTEGER NOT NULL
        CHECK (trust BETWEEN 1 AND 5),
    reliability INTEGER NOT NULL
        CHECK (reliability BETWEEN 1 AND 5),
    reciprocity INTEGER NOT NULL
        CHECK (reciprocity BETWEEN 1 AND 5),
    quality_time INTEGER NOT NULL
        CHECK (quality_time BETWEEN 1 AND 5)
);
CREATE TABLE IF NOT EXISTS analytics_results (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    results JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);