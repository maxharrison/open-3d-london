-- Accounts for people who play together. Better Auth 1.7 fixes the names and the columns of the first four tables.
CREATE TABLE "user" ("id" TEXT NOT NULL PRIMARY KEY, "name" TEXT NOT NULL, "email" TEXT NOT NULL UNIQUE, "emailVerified" INTEGER NOT NULL, "image" TEXT, "createdAt" DATE NOT NULL, "updatedAt" DATE NOT NULL);
CREATE TABLE "session" ("id" TEXT NOT NULL PRIMARY KEY, "expiresAt" DATE NOT NULL, "token" TEXT NOT NULL UNIQUE, "createdAt" DATE NOT NULL, "updatedAt" DATE NOT NULL, "ipAddress" TEXT, "userAgent" TEXT, "userId" TEXT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE);
CREATE TABLE "account" ("id" TEXT NOT NULL PRIMARY KEY, "accountId" TEXT NOT NULL, "providerId" TEXT NOT NULL, "userId" TEXT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE, "accessToken" TEXT, "refreshToken" TEXT, "idToken" TEXT, "accessTokenExpiresAt" DATE, "refreshTokenExpiresAt" DATE, "scope" TEXT, "password" TEXT, "createdAt" DATE NOT NULL, "updatedAt" DATE NOT NULL);
CREATE TABLE "verification" ("id" TEXT NOT NULL PRIMARY KEY, "identifier" TEXT NOT NULL, "value" TEXT NOT NULL, "expiresAt" DATE NOT NULL, "createdAt" DATE NOT NULL, "updatedAt" DATE NOT NULL);
CREATE INDEX "session_userId_idx" ON "session" ("userId");
CREATE INDEX "account_userId_idx" ON "account" ("userId");
CREATE INDEX "verification_identifier_idx" ON "verification" ("identifier");

-- How many sign-in emails went out on a day, for an address, for an IP address and for all. Both addresses are keyed hashes.
CREATE TABLE emails (
  day TEXT NOT NULL,
  person TEXT NOT NULL,
  sent INTEGER NOT NULL,
  last INTEGER NOT NULL, -- In milliseconds.
  PRIMARY KEY (day, person)
) WITHOUT ROWID;
CREATE TABLE payments (
  id TEXT PRIMARY KEY, -- The payment intent of Stripe.
  user TEXT NOT NULL REFERENCES user (id) ON DELETE CASCADE,
  live INTEGER NOT NULL, -- 0 for a payment in test mode, which opens nothing once the map takes real money.
  open INTEGER NOT NULL DEFAULT 0, -- 1 while it is paid, and neither refunded nor disputed.
  turn INTEGER NOT NULL DEFAULT 1 -- Of two messages at once, only the later one writes.
);
CREATE INDEX payments_user ON payments (user);
-- The page of Stripe that somebody has open, so that two tabs or a second try do not make two payments.
CREATE TABLE checkouts (
  user TEXT PRIMARY KEY REFERENCES user (id) ON DELETE CASCADE,
  session TEXT NOT NULL,
  url TEXT NOT NULL,
  ends INTEGER NOT NULL -- In milliseconds.
);
-- Who is in which room now. A new ticket for the same account ends the old one.
CREATE TABLE seats (
  user TEXT PRIMARY KEY REFERENCES user (id) ON DELETE CASCADE,
  room TEXT NOT NULL,
  ticket TEXT NOT NULL,
  seen INTEGER NOT NULL
);
-- Two people who do not see each other any more, because the first one wanted that.
CREATE TABLE hides (
  user TEXT NOT NULL REFERENCES user (id) ON DELETE CASCADE,
  other TEXT NOT NULL REFERENCES user (id) ON DELETE CASCADE,
  PRIMARY KEY (user, other)
) WITHOUT ROWID;
CREATE INDEX hides_other ON hides (other);
CREATE TABLE reports (
  id INTEGER PRIMARY KEY,
  day TEXT NOT NULL,
  about TEXT NOT NULL REFERENCES user (id) ON DELETE CASCADE,
  by TEXT REFERENCES user (id) ON DELETE SET NULL,
  reason TEXT NOT NULL,
  UNIQUE (about, by)
);
-- Accounts that the maintainer has blocked. After such an account is deleted, person is a keyed hash of its email address.
CREATE TABLE blocks (
  person TEXT PRIMARY KEY,
  time TEXT NOT NULL
);
