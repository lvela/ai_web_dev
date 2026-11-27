require "bridgetown"
require "tmpdir"

Bridgetown.load_tasks

# Run rake without specifying any command to execute a deploy build by default.
task default: :deploy

#
# Standard set of tasks, which you can customize if you wish:
#
desc "Build the Bridgetown site for deployment"
task :deploy => [:clean, "frontend:build"] do
  Bridgetown::Commands::Build.start
end

desc "Build the site in a test environment"
task :test do
  ENV["BRIDGETOWN_ENV"] = "test"
  Bridgetown::Commands::Build.start
end

desc "Runs the clean command"
task :clean do
  Bridgetown::Commands::Clean.start
end

namespace :frontend do
  desc "Build the frontend with esbuild for deployment"
  task :build do
    sh "npm run esbuild"
  end

  desc "Watch the frontend with esbuild during development"
  task :dev do
    sh "npm run esbuild-dev"
  rescue Interrupt
  end
end

#
# Add your own Rake tasks here! You can use `environment` as a prerequisite
# in order to write automations or other commands requiring a loaded site.
#
# task :my_task => :environment do
#   puts site.root_dir
#   automation do
#     say_status :rake, "I'm a Rake tast =) #{site.config.url}"
#   end
# end

desc "Regenerate the social share image (src/images/og-image.png) from design/og-image.html"
task :og_image do
  browser = %w[chromium chromium-browser google-chrome].find { system("which #{it} > /dev/null 2>&1") }
  abort "Install Chromium or Chrome to render the share image." unless browser

  # Snap-packaged Chromium can only write inside its own folder, so render there and copy.
  out_dir = File.expand_path("~/snap/chromium/common")
  out_dir = Dir.tmpdir unless Dir.exist?(out_dir)
  shot = File.join(out_dir, "og-image.png")
  sh %(#{browser} --headless --disable-gpu --hide-scrollbars --virtual-time-budget=5000 ) +
     %(--window-size=1200,630 --screenshot="#{shot}" "file://#{File.expand_path('design/og-image.html')}")
  FileUtils.cp(shot, "src/images/og-image.png")
  puts "Updated src/images/og-image.png"
end
