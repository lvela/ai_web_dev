# Site-wide settings. Reloadable metadata (title, description, venue...) lives in
# src/_data/site_metadata.yml. Restart `bin/bridgetown start` after editing this file.
# Options: https://www.bridgetownrb.com/docs/configuration/options

Bridgetown.configure do |config|
  url "https://aiwebdev.org"
  template_engine "erb"

  # Meetup times in src/_data/meetups.yml are local to San Antonio.
  timezone "America/Chicago"

  # Plain Ruby models (Meetup) live in models/.
  config.autoload_paths << "models"
end
