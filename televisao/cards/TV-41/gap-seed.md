# Gap seed — TV-41

- status: `ready`
- measured_at: 2026-12-10T11:58:07
- tip: `38f6ec87d4ca6587526e023c46bba43eac24578b`
- api_main: `/home/fabricio/git/televisao/televisao-api`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/televisao/televisao-tv-41/worktree/git/televisao/cards/TV-41`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/SupportChatController.php`
- `app/Models/Clinic.php`
- `app/Models/SupportChat.php`
- `app/Services/SupportChatService.php`

## Tests (change-set)

### `tests/Feature/SupportChat/SupportChatMarkReadTest.php`
- **describe:** mark support chat read
- **it:** clears unread count when marking the conversation read even with more than 30 messages
- **it:** returns mine null before any message and the chat after create
- **it:** returns mine null for SUPER_ADMIN (no personal clinic chat)
- **it:** rejects mark-read when message_id belongs to another chat
- **it:** locks the read cursor row while advancing so concurrent marks cannot regress
- **it:** keeps the read cursor when the cursor message was soft-deleted
- **it:** serves mine, unread count and read cursor to a doctor owner
- **it:** counts unread messages only for the own clinic chat
- **it:** does not broadcast when the deleted message belongs to a chat owned by neither clinic nor doctor
- **it:** broadcasts a message delete without an authenticated actor
- **it:** forbids a super collaborator from marking a support chat as read
- **it:** boots the support chat controller for HTTP mark-read routes
- **it:** uses morph support chat on clinic instead of the removed belongsTo

### `tests/Feature/SupportChat/SupportChatResolveTest.php`
- **describe:** resolve and reopen support chat
- **it:** resolves and reopens a support chat
- **it:** allows a super admin to resolve any clinic chat
- **it:** allows a clinic collaborator to resolve and reopen the clinic support chat
- **it:** resolves and reopens a doctor support chat for the owning doctor
- **it:** allows a super admin to resolve a doctor support chat
- **it:** broadcasts strict owner discriminators on resolve and reopen for clinic and doctor chats
- **it:** broadcasts resolve and reopen without an authenticated actor
- **it:** resolves a chat owned by neither clinic nor doctor without broadcasting
- **it:** does not trust the owner id without the matching owner type when resolving
- **it:** forbids a doctor from resolving another doctor chat
- **it:** forbids a super collaborator from resolving a clinic chat
- **it:** forbids resolve and reopen across clinics and for doctors
- **it:** keeps clinic datetime and decimal casts for support chat owners

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# TV-41 — Chat de suporte - Médico x Super

_Dumped at 2026-12-10T11:40:43-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `019d86ff-ee1b-7274-b144-d5f0c1fc4cf0`
- code: `TV-41`
- parent_id: `None`
- funnel: `728` Dev - Tele.Visão

## Description

Criação rápida

## Current funnel step

- `4150` Em andamento (catalog: **Em andamento**)

## Docs form (Finalize)

_No docs form on Dev - Tele.Visão (Finalize does not require pre-qa-docs.json)._
```

