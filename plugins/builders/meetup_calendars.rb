# Writes an .ics file for each upcoming meetup (see Meetup#ics_path), so the
# "Add to calendar" link drops the event straight into Google, Apple or Outlook.
class Builders::MeetupCalendars < SiteBuilder
  # Meetups don't list an end time; the kickoff runs 6:30 to about 8.
  DURATION = 90 * 60

  def build
    hook :site, :post_write do |site|
      Meetup.upcoming.select(&:time).each do |meetup|
        path = site.in_dest_dir(meetup.ics_path)
        FileUtils.mkdir_p(File.dirname(path))
        File.write(path, ics(meetup, site))
      end
    end
  end

  private

  def ics(meetup, site)
    # Times in meetups.yml are San Antonio time; the site's timezone setting makes Time.parse read them that way.
    starts = Time.parse("#{meetup.date.iso8601} #{meetup.time}").utc
    ends = starts + DURATION
    location = [meetup.venue, meetup.address].compact.join(", ")
    notes = [meetup.description, meetup.directions, meetup.parking, site.config.url].compact.join("\n\n")

    lines = [
      "BEGIN:VCALENDAR",
      "VERSION:2.0",
      "PRODID:-//AI Web Dev//Meetups//EN",
      "CALSCALE:GREGORIAN",
      "METHOD:PUBLISH",
      "BEGIN:VEVENT",
      "UID:#{meetup.date.iso8601}@#{URI(site.config.url).host}",
      "DTSTAMP:#{stamp(Time.now.utc)}",
      "DTSTART:#{stamp(starts)}",
      "DTEND:#{stamp(ends)}",
      "SUMMARY:#{escape("AI Web Dev: #{meetup.title}")}",
      "LOCATION:#{escape(location)}",
      "DESCRIPTION:#{escape(notes)}",
      "URL:#{site.config.url}",
      "END:VEVENT",
      "END:VCALENDAR"
    ]
    lines.map { fold(it) }.join("\r\n") + "\r\n"
  end

  def stamp(time) = time.strftime("%Y%m%dT%H%M%SZ")

  # RFC 5545 text escaping.
  def escape(text) = text.to_s.gsub("\\", "\\\\\\\\").gsub(";", "\;").gsub(",", "\\,").gsub(/\r?\n/, "\\n")

  # RFC 5545 wants lines of at most 75 bytes; continuation lines start with a space.
  def fold(line)
    chunks = []
    current = +""
    line.each_char do |char|
      if (current + char).bytesize > (chunks.empty? ? 75 : 74)
        chunks << current
        current = +""
      end
      current << char
    end
    (chunks << current).join("\r\n ")
  end
end
