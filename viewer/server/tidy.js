// Delete what is no longer needed, once a night. The privacy text names these times, so change both together.
const REPORTS = 90, BLOCKS = 365;
const day = ago => new Date(Date.now() - ago * 864e5).toISOString().slice(0, 10);

export const tidy = ({ DB }) => DB.batch([
  DB.prepare('DELETE FROM reports WHERE day < ?').bind(day(REPORTS)),
  // The block of an account that still exists stays. This is for the hash of a deleted one.
  DB.prepare('DELETE FROM blocks WHERE time < ? AND person NOT IN (SELECT id FROM user)').bind(day(BLOCKS)),
  DB.prepare('DELETE FROM emails WHERE day < ?').bind(day(0)),
  DB.prepare('DELETE FROM session WHERE expiresAt < ?').bind(new Date().toISOString()),
  DB.prepare('DELETE FROM verification WHERE expiresAt < ?').bind(new Date().toISOString()),
  DB.prepare('DELETE FROM checkouts WHERE ends < ?').bind(Date.now()),
  DB.prepare('DELETE FROM seats WHERE seen < ?').bind(Date.now() - 864e5)
]);
