# Web UI: Server-rendered Jinja2 front-end with threaded message feed

## Problem Statement

MsgBoard currently exposes only a JSON API. There is no browser-accessible interface, making the board unusable for anyone who is not sending raw HTTP requests. Users have no way to read the feed, follow a thread, or post a message without a dedicated API client.

## Solution

Add a server-rendered HTML UI to MsgBoard using Jinja2 templates and Bootstrap (CDN). The UI will expose three pages — a paginated feed, a thread detail view, and a new-message form — layered on top of the existing API without replacing it. The Message data model will be extended with a `parent_id` field to support threaded replies.

## User Stories

1. As a visitor, I want to open the board in a browser and immediately see the newest messages, so that I can read what people have posted without any setup.
2. As a visitor, I want top-level messages displayed newest-first on the feed, so that I never have to scroll past old content to see what is new.
3. As a visitor, I want each message on the feed truncated to 100 characters, so that I can scan many messages quickly without being overwhelmed by long posts.
4. As a visitor, I want replies shown indented beneath their parent message on the feed, so that I can follow the conversational structure at a glance.
5. As a visitor, I want all replies always visible on the feed (not collapsed), so that I never miss part of a thread.
6. As a visitor, I want replies nested visually to reflect their depth, so that I can see at a glance how deep a conversation goes.
7. As a visitor, I want replies beyond five levels deep to share the same indentation as level five, so that deeply nested threads remain readable without overflowing the page.
8. As a visitor, I want the feed paginated at 50 top-level messages per page, so that the page loads quickly even when the board has hundreds of messages.
9. As a visitor, I want pagination controls on the feed, so that I can navigate to older messages.
10. As a visitor, I want to click any message on the feed to open its detail view, so that I can read the full text.
11. As a visitor, I want the detail page to show the full message text, so that I am not limited to the 100-character preview.
12. As a visitor, I want the detail page to show all replies in their nested tree, so that I can read the entire thread in one place.
13. As a visitor, I want a reply button on every message and reply in the detail view, so that I can join any point in the conversation.
14. As a visitor, I want a reply form to appear in context when I click reply, so that I can write and submit a reply without leaving the thread.
15. As a visitor, I want a link to the new-message page, so that I can start a new top-level conversation.
16. As a visitor, I want a simple form on the new-message page with a text area, so that I can write and submit a message with minimal friction.
17. As a visitor, I want my message posted as anonymous when I do not provide a name, so that I can post without creating an account.
18. As a visitor, I want to be redirected to the feed after posting a new message, so that I immediately see my post in context.
19. As a visitor, I want to be redirected to the thread detail after posting a reply, so that I can see my reply in the conversation.
20. As a visitor, I want deleted messages to remove all their replies automatically, so that orphaned reply chains do not appear on the board.

## Implementation Decisions

- **`parent_id` on Message**: The `Message` model gains an optional `parent_id` integer field (null for top-level messages). This is the sole mechanism for representing reply relationships; no separate reply entity is introduced.
- **Cascade delete**: Deleting a message deletes all direct and indirect replies. This is enforced in the storage layer, not at the route level.
- **MessageTree builder**: A pure, side-effect-free function that accepts a flat list of `Message` objects and returns a nested tree structure suitable for recursive template rendering. It handles unlimited depth and is completely decoupled from storage and HTTP concerns.
- **HTML routes are separate from the JSON API**: Existing `/messages/*` JSON endpoints are unchanged. New HTML routes are added at `/` (feed), `/thread/{id}` (detail), `/new` (new-message form), `POST /new` (create top-level message), and `POST /thread/{id}/reply` (create reply).
- **Bootstrap via CDN**: Loaded from a CDN link in the base template. No build step required.
- **Visual indentation cap**: CSS caps indentation at 5 levels. Replies at depth 6+ share the depth-5 indentation class. This is a presentation-only constraint.
- **Anonymous author**: The author field is not exposed in any UI form. All messages are posted as anonymous. Name input is out of scope for this feature.
- **Jinja2 recursive macro**: The message card is implemented as a recursive Jinja2 macro or `include` that calls itself for child replies, passing the current depth to enforce the indentation cap.

## Testing Decisions

A good test verifies observable behavior — what the system produces — not how it produces it. Tests should not reach into implementation details like internal data structures or private functions.

- **MessageTree builder**: Unit-tested with hand-crafted flat message lists. Tests should assert the shape of the returned tree for known inputs: flat list with no parents, single parent with one reply, multi-level nesting, messages whose parent does not exist (orphan handling). Prior art: `tests/test_storage.py` for the pattern of constructing `Message` objects directly in test setup.
- **Storage layer changes**: Tests for cascade delete (deleting a parent removes all descendants), paginated top-level fetch (correct page size and ordering), and `parent_id` round-trip (create a reply, retrieve it, assert `parent_id` is preserved). Prior art: `tests/test_storage.py`.
- **HTML routes**: Integration tests using FastAPI's `TestClient`. Assert HTTP status codes, presence of key text/HTML fragments in the response body, and redirect targets after form submission. Prior art: `tests/test_main.py`.

## Out of Scope

- User authentication and named accounts
- Editing or deleting messages from the UI
- Search or filtering of messages
- Reactions, likes, or other social features
- Real-time updates (WebSocket or polling)
- Mobile-specific layout or responsive design beyond Bootstrap defaults
- Rich text or markdown rendering in messages

## Further Notes

- The existing JSON API must remain fully functional and unchanged; the HTML UI is additive.
- CONTEXT.md has been updated to reflect the `Reply` entity, the revised `Thread` definition, and the updated `Feed` definition with pagination semantics.
