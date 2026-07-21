# Firebase Security Rules

This folder was missing from the project until this integration review —
Firestore and Storage security rules had only ever been described
conceptually in the architecture document, never generated as deployable
files. Without them, a fresh Firebase project defaults to either fully
locked (test mode expired) or fully open (test mode active) rules — neither
of which is safe to ship.

## Deploying

Requires the [Firebase CLI](https://firebase.google.com/docs/cli):

```bash
npm install -g firebase-tools
firebase login
firebase use <your-firebase-project-id>
firebase deploy --only firestore:rules,storage:rules --config firebase-config/firebase.json
```

Or, paste the contents of `firestore.rules` / `storage.rules` directly into
the Firebase Console under Firestore Database → Rules and Storage → Rules.

## What these rules enforce

- **Per-user data isolation**: a user can only read/delete their own
  `prediction_history` records and their own uploaded images — checked
  against the record's actual `uid` field (Firestore) or the storage path's
  `uid` segment (Storage), never a client-supplied value.
- **No client-side prediction fabrication**: `prediction_history` documents
  can only be created by the Flask backend (via the Admin SDK, which
  bypasses these rules). A client attempting to write a prediction document
  directly is rejected — this prevents a malicious user from faking a
  disease diagnosis.
- **Upload validation**: Storage rejects uploads over 10MB or with a
  non-image content type, as a second layer of validation beyond the
  frontend's own client-side checks (which could be bypassed by a direct
  API call).
- **Deny-by-default fallback**: any collection/path not explicitly matched
  is denied entirely, so a future addition to the app that forgets to add a
  rule fails closed, not open.

## Keep in sync

The 10MB size limit in `storage.rules` is hardcoded (Storage rules cannot
read application environment variables) — if `MAX_UPLOAD_SIZE_MB` /
`VITE_MAX_UPLOAD_SIZE_MB` are ever changed in the backend/frontend `.env`
files, update `storage.rules` to match and redeploy.

## Environments

Use **separate Firebase projects** for development and production (e.g.
`crop-disease-detector-dev` / `crop-disease-detector-prod`), each with these
same rules deployed independently — never share one Firebase project's
Firestore/Storage between dev and prod.