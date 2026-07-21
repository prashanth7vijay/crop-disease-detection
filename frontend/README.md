# CropCare AI — Frontend

A production-ready React SPA for AI-powered crop disease detection. Built with
Vite, Tailwind CSS, Firebase Authentication, Cloudinary, and a Flask REST backend.

---

## Tech Stack

| Concern | Choice |
|---|---|
| Framework | React 19 + Vite |
| Language | JavaScript (JSX) |
| Styling | Tailwind CSS |
| Routing | React Router DOM v6 |
| State | React Context API |
| HTTP | Axios |
| Auth | Firebase Authentication |
| Image Storage | Cloudinary |
| Animation | Framer Motion |
| Charts | Recharts |
| Notifications | react-hot-toast |
| File Upload | react-dropzone + browser-image-compression |
| PDF Reports | jsPDF |
| Icons | react-icons |

---

## Getting Started

### 1. Install dependencies

```bash
npm install
```

### 2. Configure environment variables

Copy the example file and fill in your Firebase project's web app config:

```bash
cp .env.example .env
```

See [Environment Variables](#environment-variables) below for what each value means.

### 3. Run the dev server

```bash
npm run dev
```

The app runs at `http://localhost:5173`. This must match the backend's
`ALLOWED_ORIGINS` config for API calls to succeed (CORS).

### 4. Build for production

```bash
npm run build
```

Output is written to `dist/`. Preview the production build locally with:

```bash
npm run preview
```

### 5. Lint

```bash
npm run lint
```

---

## Environment Variables

| Variable | Description |
|---|---|
| `VITE_API_BASE_URL` | Base URL of the Flask backend API, e.g. `http://localhost:5000/api` in dev, or your Render URL in production. |
| `VITE_FIREBASE_API_KEY` | Firebase web app config — **not a secret**, safe to expose in a bundled SPA. Security is enforced by Firestore security rules on the backend project, not by hiding these values. |
| `VITE_FIREBASE_AUTH_DOMAIN` | Firebase web app config. |
| `VITE_FIREBASE_PROJECT_ID` | Firebase web app config. |
| `VITE_FIREBASE_STORAGE_BUCKET` | Firebase web app config. Unused since the migration to Cloudinary for image storage — retained only in case Firebase Storage is reintroduced later. |
| `VITE_FIREBASE_MESSAGING_SENDER_ID` | Firebase web app config. |
| `VITE_FIREBASE_APP_ID` | Firebase web app config. |
| `VITE_CLOUDINARY_CLOUD_NAME` | Your Cloudinary cloud name — found on your Cloudinary dashboard. Not a secret. |
| `VITE_CLOUDINARY_UPLOAD_PRESET` | An **unsigned** upload preset configured in your Cloudinary dashboard (Settings → Upload → Upload presets). Must be unsigned — never put an API secret in frontend code. |
| `VITE_MAX_UPLOAD_SIZE_MB` | Should mirror the backend's `MAX_UPLOAD_SIZE_MB` so client-side validation matches server-side limits. |
| `VITE_ALLOWED_IMAGE_TYPES` | Comma-separated MIME types accepted by the uploader. |

All `VITE_*` variables are read once, centrally, in `src/constants/config.js` —
no other file calls `import.meta.env` directly.

---

## Folder Structure

```
src/
├── main.jsx / App.jsx        # Entry point + provider composition root
├── assets/                   # Images, illustrations
├── firebase/                 # Firebase SDK init + Auth service wrappers
├── services/                 # Axios instance + one file per backend resource
├── context/                  # Auth, Theme, Prediction, History providers
├── hooks/                    # useAuth, useTheme, usePrediction, useHistory, useDebounce
├── router/                   # Route config, ProtectedRoute, GuestRoute
├── layouts/                  # MarketingLayout, AuthLayout, DashboardLayout
├── pages/                    # Route-level components (marketing/ auth/ dashboard/)
├── components/                # Reusable, presentation-only components
│   ├── common/                    # Button, Input, Card, Modal, Loader, Skeleton, etc.
│   ├── layout/                    # Navbar, Sidebar, Footer, ThemeToggle
│   ├── upload/                    # FileUploader, UploadProgressBar
│   ├── prediction/                # PredictionCard, ConfidenceMeter, TopPredictionsList
│   ├── history/                   # HistoryCard, FilterBar
│   └── dashboard/                 # StatCard, TopDiseasesChart
├── utils/                    # validators, imageCompression, pdfGenerator, errorMessages
├── constants/                # routes.js, config.js
└── styles/                   # Tailwind entry CSS
```

See inline file-level docstrings throughout the codebase for the reasoning
behind each architectural boundary (e.g., why `services/` and `firebase/` are
the only two folders allowed to perform I/O).

---

## Architecture Notes

- **Direct-to-cloud uploads.** Images are uploaded straight from the browser
  to Cloudinary (`services/cloudinaryService.js`, via an unsigned upload
  preset); the Flask backend only ever receives an image URL / public ID
  reference for the `/predict` call, never the raw image bytes. This keeps
  the backend cheap to scale. (Image hosting was originally Firebase
  Storage; it was migrated to Cloudinary to avoid requiring a billing-enabled
  Firebase plan — Authentication and Firestore are unaffected and remain on
  Firebase.)
- **No custom JWT.** Firebase ID tokens *are* JWTs — the backend only verifies
  tokens this app's Firebase Auth SDK already issued. There is no
  `/register`, `/login`, or `/forgot-password` route on the Flask API at all;
  those flows are 100% client-side Firebase Auth SDK calls.
- **Context, not Redux.** Auth/Theme/Prediction/History state is simple
  enough that Context + local `useState` covers it without the boilerplate a
  state library would add. `HistoryContext` in particular is not a data
  cache — it's a single version counter used to invalidate stale data across
  pages after a delete.
- **Route-level code splitting.** Every page is `React.lazy()`-loaded; the
  initial bundle only ships the app shell. Heavy vendor libraries (Firebase,
  Recharts, jsPDF, Framer Motion) are further split into their own
  `manualChunks` in `vite.config.js` so they're cached independently of
  route code.

---

## Deployment (Vercel)

1. Push this repository to GitHub.
2. Import the project in Vercel, framework preset: **Vite**.
3. Set the environment variables from `.env.example` in the Vercel project
   settings (both Production and Preview environments).
4. Set `VITE_API_BASE_URL` to your deployed Render backend's URL.
5. Deploy. Vercel auto-builds on every push to `main` and gives PR preview
   deployments for free.

Ensure the backend's `ALLOWED_ORIGINS` includes your final Vercel domain, or
every API call will fail CORS.