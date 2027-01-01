# The Missing Class

Website for [The Missing Class](https://www.youtube.com/@TheMissingClass): free, hand-drawn lessons on AI and money.

Plain HTML, CSS and JavaScript. No framework and nothing to install.

| File | What it is |
| --- | --- |
| `course.json` | All 60 days, and which ones are live |
| `build.py` | Makes `index.html` and `day-01.html` from `course.json` |
| `site.css`, `fonts/`, `img/`, `art.json` | The look and the drawings |
| `config.js` | Supabase address, publishable key and Google client ID (all public) |
| `db.js` | Sends guesses and shows the shared counts |
| `member.js` | Google sign-in, learner number, saved progress, locked bonuses |
| `supabase/` | The SQL that made the database, in order |
| `vendor/` | The Supabase browser library |

## Change something

1. Edit `course.json` or `build.py`.
2. Run `python3 build.py`.
3. Open `index.html` to check it, then commit.

To show the Day 1 video, put its YouTube ID in `course.json` under `live`, `1`, `video`, and build again.

## Search engines

`build.py` also writes the titles, descriptions, sharing previews, structured data, `sitemap.xml`, `robots.txt` and `404.html`. When a new day goes live, add its `video`, `date` and `length` in `course.json`, change `updated`, put its words in `transcripts/`, and build again.

## Database

Supabase project `the-missing-class`. Both SQL files have already been run there, so only run them on a new project.

- See who has joined: Supabase, Table Editor, `tmc_member_list`.
- Locked bonuses live only in the `tmc_bonus` table. Never put their text in this repository, because anyone can read it.
- Never commit a Supabase secret key or the Google client secret.

Lessons work without the database and without signing in.
