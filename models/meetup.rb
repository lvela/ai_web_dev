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

  attr_reader :title, :date, :time, :venue, :address, :description, :rsvp_url, :recap_url, :talks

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
    @description = attrs["description"]
    @rsvp_url    = presence(attrs["rsvp_url"])
    @recap_url   = presence(attrs["recap_url"])
    @talks       = Array(attrs["talks"]).map do |t|
      t = t.to_h.transform_keys(&:to_s)
      Talk.new(speaker: t["speaker"], title: t["title"], link: presence(t["link"]))
    end
  end

  def map_url
    return unless address

    "https://www.google.com/maps/search/?api=1&query=#{URI.encode_www_form_component([venue, address].compact.join(", "))}"
  end

  def upcoming? = date >= Date.today
  def past? = !upcoming?

  private

  def presence(value) = value.to_s.strip.empty? ? nil : value
end
