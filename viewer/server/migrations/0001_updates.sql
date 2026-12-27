CREATE TABLE updates (
  email TEXT PRIMARY KEY,
  multiplayer INTEGER NOT NULL,
  time TEXT NOT NULL,
  consent INTEGER NOT NULL, -- The version in src/consent.js.
  token TEXT NOT NULL UNIQUE, -- For the links in emails.
  confirmed INTEGER NOT NULL DEFAULT 0 -- 1 once the person has opened the link in a first email.
);
