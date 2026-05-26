# MsgBoard Context

MsgBoard is a simple message board application where users can post, view, and discuss messages on a single boards or channels. The codebase is centered on managing user-authored messages, preserving order and ownership, and exposing a lightweight workflow for creating and browsing content.

## Core entities

- **User**: A person or account that interacts with the message board. Users can create messages and may perform actions like editing, deleting, or reacting to content depending on the application’s rules.
- **Message**: A single post or comment authored by a user. A message contains text content, metadata such as author and timestamp, and an optional `parent_id` referencing another message. Top-level messages have no parent; replies have a `parent_id`.
- **Reply**: A message with a `parent_id` that references another message. Replies can be nested to unlimited depth, forming a tree.
- **Thread**: A top-level message together with all of its direct and indirect replies. Threads can be arbitrarily deep.
- **Session / Authentication**: The mechanism that identifies a user across requests. Sessions enable the application to determine who is posting, editing, or deleting messages.

> Initial implementation focuses on the `Message` entity and uses a file-backed store instead of a database.

## Key workflows

- **Posting a message**: A signed-in user creates a new message by submitting text and optional metadata. The message is stored with the author identity and creation timestamp.
- **Viewing messages**: Users browse the board to see the latest messages, typically ordered by creation time. The message view may include author details, timestamps, and reply context.
- **Replying to a message**: A user may reply to any message (top-level or a reply), creating a nested thread. Replies preserve a parent-child relationship via `parent_id` so conversation context is maintained. Deleting a message cascades to all its replies.
- **Editing / deleting messages**: Users can modify or remove their own messages. The application must enforce that only the original author (or an administrator) may change or delete a message.
- **Authentication flow**: Users sign in to the system to gain access to posting and moderation features. Anonymous viewers are allowed to read messages.

## Terminology

- **Author**: The user who created a message.
- **Post**: Another name for a message.
- **Thread**: A linked sequence of messages formed by replies.
- **Feed**: The paginated list of top-level messages presented on the board, ordered newest first. Each feed page shows 50 top-level messages with all their replies inline.

## Constraints and assumptions

- Messages are immutable in the sense that edits should be auditable and only allowed by the message author or an authorized moderator.
- Message creation must associate content with an authenticated user.
- The application is optimized for simple, low-friction posting and browsing rather than complex social features.

## Glossary

- **Message board**: A place for users to post short messages and hold conversations.
- **Thread**: A conversation formed by replies to a message.
- **User session**: The current authenticated identity associated with a browser or client.

## Notes for contributors

- Keep the domain language consistent across code, comments, and documentation.
- When adding features, update this file with new entities, workflows, or business rules.
- Use ADRs in `docs/adr/` for major architectural decisions, and refer back to this context when explaining the domain model.
