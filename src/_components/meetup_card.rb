class MeetupCard < Bridgetown::Component
  def initialize(meetup:, featured: false)
    @meetup, @featured = meetup, featured
  end

  def rsvp_url = @meetup.rsvp_url

  def month = @meetup.date.strftime("%b")
  def day = @meetup.date.day
  def full_date = @meetup.date.strftime("%A, %B %-d, %Y")

  def classes = ["meetup-card", (@featured ? "is-featured" : nil), (@meetup.past? ? "is-past" : nil)].compact.join(" ")
end
