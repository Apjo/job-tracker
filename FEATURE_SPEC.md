# Feature: Archive applications

Add the ability to archive an application so it's hidden from the default
view but not deleted.

## Backend
- Add `archived: bool` (default `False`) to `Application` model.
- `GET /applications/` excludes archived applications by default; add a
  query param `include_archived: bool = False` to include them.
- `PATCH /applications/{id}` must support toggling `archived` (add it to
  `ApplicationUpdate`).
- `ApplicationOut` must include `archived`.

## Frontend
- Add an "Archive" / "Unarchive" button on the Application Detail page.
- Add a "Show archived" checkbox to the Applications list FilterBar; when
  checked, pass `include_archived=true`.
- Archived applications should look visually distinct in the list (e.g.
  dimmed card).

## Acceptance criteria
- Archiving an application removes it from the default `/applications` list.
- Checking "Show archived" brings it back into view.
- Unarchiving restores default visibility.
- Dashboard stats (`total`, `by_status`) still count archived applications
  (archiving is a visibility feature, not a deletion).
