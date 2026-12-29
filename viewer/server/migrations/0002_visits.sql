-- Where people go: totals of all visitors for each day, and nothing about any one of them.
CREATE TABLE visits (
  day TEXT NOT NULL, -- Such as 2026-12-29, in UTC.
  square TEXT NOT NULL, -- The column and row of a cell of 768 m, such as 20_10.
  way TEXT NOT NULL, -- walk, cycle, drive, fly, tube or look.
  starts INTEGER NOT NULL, -- Trips that began here. They are not visits.
  visits INTEGER NOT NULL, -- How often somebody came in from another square.
  seconds INTEGER NOT NULL,
  PRIMARY KEY (day, square, way)
) WITHOUT ROWID;
