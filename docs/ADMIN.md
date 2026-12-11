# Admin guide

## Becoming an admin

Set these on the API host and on the bot host:

| Variable | Meaning |
|---|---|
| `ADMIN_USERNAMES` | Comma-separated web usernames. They get an Admin section in Settings. |
| `ADMIN_USER_IDS` | Comma-separated user ids. A Telegram id works for the bot; `/api/auth/me` shows a web account's id. |

## Owner and staff

The accounts named in `ADMIN_USERNAMES` / `ADMIN_USER_IDS` are the **owners**. They can do everything, and in
Settings → Owner they can:

- appoint any player as **staff** and tick exactly what that person may do (edit the guide and updates, review ideas,
  read reports, see server health, look up players, give items, change scene images), change that later, or remove
  them (it takes effect at once). Staff are stored in the database, so no extra environment setting is needed;
- open the animation lab, which plays the game's animations (evolution, battle effects, the HP bar, and a Mega
  Evolution preview) with any Pokémon, as often as you like. To add an animation, add an entry to
  `components/anim/registry.tsx`.

Staff can use only the permissions they were given and cannot appoint anyone or open the staff list.

The server checks the signed login token. Hiding the panel is cosmetic: a normal account calling an admin endpoint
receives `403`.

## What admins can do

On the website (Settings → Admin) or in Telegram:

- `/give <username|id> coins <n>` (a negative number removes coins)
- `/give <username|id> item <name> <qty>`, for example `potion`, `revive`, `rare_candy`, `trade_cable`, `fire_stone`
- `/give <username|id> ball <pokeball|greatball|ultraball|masterball> <qty>`
- `/give <username|id> pokemon <species> [level] [shiny]`: added to the team, or to storage if the team is full
- `/give <username|id> heal`: fully heals and revives the team
- `/whois <username|id>`: team, items and coins

If two players share a username the command refuses and lists their ids; use an id. Admin actions are written to
the server log with the acting account.

## Scene images

Settings → Admin → Scene images. Slots: `region_kanto` to `region_paldea`, `route`, `town`, `care_center`,
`starter_lab`, `gym`, `league`. Enter an `https://` image URL, or a path such as `/scenes/kanto.png` for a file under
`public/scenes/`. Saving an empty value restores the built-in scene. Requires the `site_assets` table from
`database/schema.sql`. Changes appear immediately for the admin and within the cache lifetime
(`ASSETS_CACHE_S`, 60 s) elsewhere.

## Endpoints

| Endpoint | Returns |
|---|---|
| `GET /api/admin/feedback` | Bug reports and ideas sent from Settings. |
| `GET /api/metrics` | Request and database timing since the last restart. |
| `GET /api/admin/db-health` | Database-side statistics. |
| `GET /api/admin/db-explain` | Execution plan of a named query. |
