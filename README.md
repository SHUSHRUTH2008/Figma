# Ex09 Event Registration Web Application
# Date:04/12/26
# AIM:
To design, develop and deploy a web application for event registration.

# DESIGN STEPS:
## Step 1:
Create a new frame.

## Step 2:
Select any one preset size of your choice.

## Step 3:
Select the shapes you need.

## Step 4:
Import images as needed.

## Step 5:
Create pages based on your need and link them.

## Step 6:
Validate the HTML and CSS code.

## Step 6:
Publish the website in the given URL.

# DESIGN TOOL:
Figma

# CODE:
~~~

{% extends "base.html" %}
{% block title %}Organizer dashboard{% endblock %}
{% block content %}
<section><div class="wrap">
  <div class="section-head"><h1 style="font-size:2.3rem;margin:0">Organizer dashboard</h1><a class="btn ghost small" href="{{ url_for('admin_logout') }}">Sign out</a></div>
  <div class="stats">
    <div class="stat"><b>{{ events|length }}</b>Events</div>
    <div class="stat"><b>{{ events|sum(attribute='taken') }}</b>Registrations</div>
    <div class="stat"><b>{{ events|sum(attribute='capacity') }}</b>Total seats</div>
  </div>

  <details class="new-event">
    <summary>Add an event</summary>
    <form method="post" action="{{ url_for('admin_new_event') }}" style="margin-top:16px">
      <div class="two">
        <div class="field"><label for="title">Title</label><input id="title" name="title" required></div>
        <div class="field"><label for="category">Category</label><select id="category" name="category">{% for c in categories %}<option>{{ c }}</option>{% endfor %}</select></div>
      </div>
      <div class="field"><label for="description">Description</label><textarea id="description" name="description" rows="3" required></textarea></div>
      <div class="two">
        <div class="field"><label for="venue">Venue</label><input id="venue" name="venue" required></div>
        <div class="field"><label for="organizer">Organizer</label><input id="organizer" name="organizer" required></div>
        <div class="field"><label for="event_date">Date</label><input id="event_date" name="event_date" type="date" required></div>
        <div class="field"><label for="start_time">Start time</label><input id="start_time" name="start_time" type="time" required></div>
        <div class="field"><label for="capacity">Seats</label><input id="capacity" name="capacity" type="number" min="1" required></div>
        <div class="field"><label for="fee">Fee in Rs. (0 for free)</label><input id="fee" name="fee" type="number" min="0" value="0"></div>
        <div class="field"><label for="team_max">Max team size (1 for individual)</label><input id="team_max" name="team_max" type="number" min="1" value="1"></div>
      </div>
      <button class="btn gold" type="submit">Save event</button>
    </form>
  </details>

  <h2>Events</h2>
  <div class="table-wrap" style="margin-bottom:36px"><table>
    <tr><th>Event</th><th>Date</th><th>Registered</th><th></th></tr>
    {% for e in events %}
    <tr><td>{{ e.title }}</td><td>{{ e.event_date|fdate }}</td><td>{{ e.taken }} / {{ e.capacity }}</td>
      <td><a class="btn ghost small" href="{{ url_for('admin', event=e.id) }}">View list</a>
        <form method="post" action="{{ url_for('admin_delete_event', event_id=e.id) }}" style="display:inline" onsubmit="return confirm('Delete this event and all its registrations?')"><button class="btn danger small" type="submit">Delete</button></form></td></tr>
    {% endfor %}
  </table></div>

  <div class="section-head"><h2 style="margin:0">Registrations{% if event_filter %} (filtered){% endif %}</h2>
    <div><a class="btn small" href="{{ url_for('admin_export', event=event_filter) if event_filter else url_for('admin_export') }}">Download CSV</a>
    {% if event_filter %}<a class="btn ghost small" href="{{ url_for('admin') }}">Show all</a>{% endif %}</div></div>
  {% if regs %}
  <div class="table-wrap"><table>
    <tr><th>Ticket</th><th>Event</th><th>Name</th><th>Register no</th><th>Department</th><th>Year</th><th>Phone</th><th>Email</th><th>Team</th></tr>
    {% for r in regs %}
    <tr><td>{{ r.ticket_code }}</td><td>{{ r.title }}</td><td>{{ r.name }}</td><td>{{ r.reg_no }}</td><td>{{ r.department }}</td><td>{{ r.year }}</td><td>{{ r.phone }}</td><td>{{ r.email }}</td><td>{% if r.team_size > 1 %}{{ r.team_name }} ({{ r.team_size }}){% else %}Individual{% endif %}</td></tr>
    {% endfor %}
  </table></div>
  {% else %}<div class="empty"><h3>No registrations yet</h3><p style="margin-inline:auto">They appear here as students sign up.</p></div>{% endif %}
</div></section>
{% endblock %}

~~~
# OUTPUT:

![alt text](<static/Screenshot 2026-12-04 222645.png>)

![alt text](<static/js/Screenshot 2026-12-04 222628.png>)


# RESULT:
The program to design, develop and deploy a web application for event registration is completed successfully.
