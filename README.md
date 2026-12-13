# AI Web Dev

The website for **AI Web Dev**, a friendly San Antonio meetup for developers building
web apps with AI. It grew out of SA Ruby Coders. Built with [Bridgetown](https://www.bridgetownrb.com), a Ruby
static site generator that feels a lot like Rails (ERB, layouts, partials, components).

**What the group is about lives in [`ABOUT.md`](ABOUT.md).** It's the source of truth
for the mission, values, and social media copy.

## Setup

Ruby and Node versions are pinned in `.tool-versions` (works with [mise](https://mise.jdx.dev) or asdf).

```sh
mise install          # Ruby 4.0 + Node
bundle install
npm install
bin/bridgetown start  # http://localhost:4000, with live reload
```

## Everyday tasks

| I want to… | Edit |
|---|---|
| **Add or update a meetup** | `src/_data/meetups.yml` |
| Change links (join, chat, email), venue, organizers | `src/_data/site_metadata.yml` |
| Change landing page copy | `src/index.erb` |
| Change the look | `frontend/styles/index.css` |
| Change the code of conduct | `src/conduct.md` |
| Regenerate the social share image | edit `design/og-image.html`, then `bundle exec rake og_image` |
| Rebuild the logo from the original artwork | `python3 design/recolor_logo.py` |
| Rebuild the favicons and nav icon | `python3 design/make_icons.py` (shapes in `design/icons/`) |

Meetups need only a `title` and `date`. Give a `time` like `"6:30 PM"` or `"6 PM"` and
the site also offers an "Add to calendar" file; anything else ("TBD", a range) just
skips it. Order doesn't matter: the `Meetup` model
(`models/meetup.rb`) sorts them and splits them into upcoming and past. The site
puts them in the right section at build time.

## Rails folks, here's the map

| Rails | Here |
|---|---|
| `app/views/layouts/` | `src/_layouts/` |
| partials (`_footer.html.erb`) | `src/_partials/` → `render "footer"` |
| ViewComponent | `src/_components/meetup_card.rb` + `.erb` |
| `app/models/` | `models/` (plain Ruby, autoloaded by Zeitwerk) |
| `config/initializers/` | `config/initializers.rb` |
| DB / seeds | YAML in `src/_data/` → `site.data.*` |

## Deploying

`.github/workflows/deploy.yml` builds and publishes to **GitHub Pages** on every push
to `main`. It also rebuilds **nightly**, so a meetup moves to "Past" the day after it
happens, with no commit needed.

1. Push this repo to GitHub.
2. Settings → Pages → Source: **GitHub Actions**.
3. `url` in `config/initializers.rb` must be the live domain (`https://aiwebdev.org`).
   Social previews and calendar files use it.

Netlify, Render, or any static host also works: the build command is
`bin/bridgetown deploy` and the output folder is `output/`.
