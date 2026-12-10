# Browser and Device Testing Checklist

## Desktop browsers

- Chrome desktop, latest stable
- Edge desktop, latest stable
- Firefox desktop, latest stable

## Device viewports

- 360x800 mobile
- 390x844 mobile
- 768x1024 tablet
- 1280x720 laptop
- 1440x900 desktop
- 1920x1080 desktop

## Authentication

- Registration validation appears inline.
- Public registration cannot create an admin.
- Login, logout, and session expiry work.
- Disabled users lose route access.
- Role dashboards redirect or deny unauthorized users.
- POST actions reject missing or invalid CSRF tokens outside testing mode.

## Resource and booking flows

- Resource search and category filters work.
- Resource cards and images fit without clipping.
- Date fields reject past dates.
- Invalid and overlapping intervals show clear errors.
- Booking history and status badges are readable.
- Cancel and decision actions update status immediately.
- Archived resources cannot accept new bookings.

## Responsive layout

- Sidebar opens and closes at mobile widths.
- Tables scroll or reflow without overlapping controls.
- Auth forms fit screen width.
- Resource cards use a valid grid at mobile and tablet widths.
- Edit forms and decision actions do not overflow.
- Navigation is accessible with keyboard and touch.

## Evidence to collect

Record only real evidence:

- Browser and viewport used
- Date and time checked
- Screenshot file name and route
- Pass/fail result
- Console/network errors
- Azure URL or local URL tested

Do not add screenshots or successful test claims until they exist.
