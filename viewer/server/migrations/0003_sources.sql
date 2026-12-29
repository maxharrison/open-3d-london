-- How many visits came through a link that names its site, for each day. They are not tied to the squares in visits.
CREATE TABLE sources (
  day TEXT NOT NULL, -- Such as 2026-12-29, in UTC.
  source TEXT NOT NULL, -- One of the names in src/sources.js.
  visits INTEGER NOT NULL,
  PRIMARY KEY (day, source)
) WITHOUT ROWID;
