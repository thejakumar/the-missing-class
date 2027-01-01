# The Missing Class

Website for [The Missing Class](https://www.youtube.com/@TheMissingClass): free, hand-drawn lessons on AI and money.

Plain HTML, CSS and JavaScript. No framework and nothing to install.

| File | What it is |
| --- | --- |
| `course.json` | All 60 days, and which ones are live |
| `build.py` | Makes `index.html` and `day-01.html` from `course.json` |
| `site.css`, `fonts/`, `img/`, `art.json` | The look and the drawings |
| `config.js` | Supabase address and publishable key |
| `db.js` | Sends guesses and shows the shared counts |
| `supabase/schema.sql` | Creates the two tables and three functions |

## Change something

1. Edit `course.json` or `build.py`.
2. Run `python3 build.py`.
3. Open `index.html` to check it, then commit.

To show the Day 1 video, put its YouTube ID in `course.json` under `live`, `1`, `video`, and build again.

## Database

1. Create a free Supabase project.
2. Run `supabase/schema.sql` once in its SQL editor.
3. Put the project URL and the **publishable** key in `config.js`. Never commit a secret key.

The site stores a random ID, a yes or no guess, and which days are marked done. No names or emails. If the database is paused or offline, the lessons still work.
