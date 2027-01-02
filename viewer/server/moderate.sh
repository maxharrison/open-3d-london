#!/usr/bin/env bash
# Look after the public rooms: ./viewer/server/moderate.sh reports | block PLAYER | unblock PLAYER | close REPORT
# PLAYER is the code in the column about. A blocked person is out of the room within half a minute. Add --local to try it here.
set -euo pipefail
cd "$(dirname "$0")/.."
what=${1:-reports} id=${2:-} where=--remote
[[ ${!#} == --local ]] && where=--local
if [[ $what == reports ]]; then
  sql="SELECT id, day, about, reason, (SELECT COUNT(*) FROM reports AS r WHERE r.about = reports.about) AS times, EXISTS (SELECT 1 FROM blocks WHERE person = about) AS blocked FROM reports ORDER BY day DESC"
elif [[ $what == block && $id =~ ^[A-Za-z0-9]{16,64}$ ]]; then
  sql="INSERT OR IGNORE INTO blocks (person, time) SELECT id, date('now') FROM user WHERE id = '$id' RETURNING person"
elif [[ $what == unblock && $id =~ ^[A-Za-z0-9]{16,64}$ ]]; then
  sql="DELETE FROM blocks WHERE person = '$id' RETURNING person"
elif [[ $what == close && $id =~ ^[0-9]+$ ]]; then
  sql="DELETE FROM reports WHERE id = $id"
else
  sed -n 2,3p server/moderate.sh >&2
  exit 1
fi
npx --yes wrangler@4.177.0 d1 execute open-3d-london-updates "$where" --config wrangler.jsonc --command "$sql"
