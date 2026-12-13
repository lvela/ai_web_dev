# A meetup, loaded from src/_data/meetups.yml.
#
# Works like a tiny ActiveRecord-ish model:
#   Meetup.upcoming  # => soonest first
#   Meetup.past      # => most recent first
#   Meetup.next      # => the next one, or nil
#
# "Upcoming" is decided when the site is built, so the deploy workflow
# rebuilds every night and meetups move to "Past" on their own.
class Meetup
  Talk = Data.define(:speaker, :title, :link)
  AgendaItem = Data.define(:time, :item)

  attr_reader :title, :date, :time, :venue, :address, :description, :rsvp_url, :recap_url, :talks, :agenda, :directions, :parking, :parking_garage, :parking_url

  def self.all
    Array(Bridgetown::Current.site.data.meetups).map { new(it) }.sort_by(&:date)
  end

  def self.upcoming = all.select(&:upcoming?)
  def self.past = all.reject(&:upcoming?).reverse
  def self.next = upcoming.first

  def initialize(attrs)
    attrs = attrs.to_h.transform_keys(&:to_s)
    @title       = attrs.fetch("title")
    @date        = Date.parse(attrs.fetch("date").to_s)
    @time        = attrs["time"]
    # Convention: meetups happen at the default venue unless they say otherwise.
    defaults     = Bridgetown::Current.site.metadata
    @venue       = presence(attrs["venue"]) || defaults.venue
    @address     = presence(attrs["address"]) || (attrs["venue"] ? nil : defaults.venue_address)
    @directions  = presence(attrs["directions"]) || (attrs["venue"] ? nil : presence(defaults.venue_directions))
    @parking     = presence(attrs["parking"]) || (attrs["venue"] ? nil : presence(defaults.venue_parking))
    @parking_garage = presence(attrs["parking_garage"]) || (attrs["venue"] ? nil : presence(defaults.venue_parking_garage))
    @parking_url = presence(attrs["parking_url"]) || (attrs["venue"] ? nil : presence(defaults.venue_parking_url))
    @description = attrs["description"]
    @rsvp_url    = presence(attrs["rsvp_url"])
    @recap_url   = presence(attrs["recap_url"])
    @talks       = Array(attrs["talks"]).map do |t|
      t = t.to_h.transform_keys(&:to_s)
      Talk.new(speaker: t["speaker"], title: t["title"], link: presence(t["link"]))
    end
    @agenda      = Array(attrs["agenda"]).map do |a|
      a = a.to_h.transform_keys(&:to_s)
      AgendaItem.new(time: a["time"].to_s, item: a["item"].to_s)
    end
  end

  # Google Maps search link for a place. Also used for the default venue when no meetup is scheduled.
  def self.map_url_for(venue, address)
    return if address.to_s.strip.empty?

    "https://www.google.com/maps/search/?api=1&query=#{URI.encode_www_form_component([venue, address].compact.join(", "))}"
  end

  def map_url = self.class.map_url_for(venue, address)

  # Start time in San Antonio time (the site's timezone), or nil when `time` isn't a
  # plain clock time like "6:30 PM" or "6 PM". A range or "TBD" gets no calendar file
  # rather than a wrong one.
  def starts_at
    return @starts_at if defined?(@starts_at)

    @starts_at = ["%I:%M %p", "%I %p"].lazy.filter_map do |format|
      Time.strptime("#{date.iso8601} #{time.to_s.strip}", "%Y-%m-%d #{format}")
    rescue ArgumentError
      nil
    end.first
  end

  # Calendar file for this meetup, written by plugins/builders/meetup_calendars.rb.
  def ics_path = "/calendar/#{date.iso8601}.ics"

  def upcoming? = date >= Date.today
  def past? = !upcoming?

  private

  def presence(value) = value.to_s.strip.empty? ? nil : value
end
