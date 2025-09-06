🎥 YouTube Video Summarizer

An AI-powered web app that generates summaries of YouTube videos in seconds using Firebase authentication, Hugging Face models, and a React frontend.

🚀 Features

🔑 Authentication with Firebase (Google login / Email login).

🎬 Paste YouTube URL → get instant AI-powered summary.

💾 Save summaries to your personal history.

🗑 Delete summaries anytime (with confirmation + toast message).

📜 History Page → see all your past summaries.

🎨 Modern UI/UX with TailwindCSS + animations.

📋 One-click copy summary to clipboard.

⚡ Powered by Hugging Face models for better summarization.

🛠️ Tech Stack

Frontend → React + Vite + TailwindCSS

Authentication → Firebase Auth

Database → Firebase Firestore

Backend (API) → Node.js + Express (handles Hugging Face summarization + history saving)

AI Models → Hugging Face Transformers (e.g., facebook/bart-large-cnn, google/pegasus-xsum)

UI Components → Lucide Icons
 + Toasts (react-hot-toast)

📂 Project Structure
youtube-summarizer/
│
├── src/
│   ├── components/     # React components
│   │   ├── Dashboard.jsx
│   │   ├── History.jsx
│   │   ├── LoadingSpinner.jsx
│   │   └── ...
│   ├── services/
│   │   └── api.js      # API calls (summarize, delete, history)
│   ├── firebase.js     # Firebase config
│   ├── App.jsx         # Routes
│   └── main.jsx
│
├── .env.local          # Environment variables (ignored by Git)
├── package.json
└── README.md

⚙️ Setup & Installation
1️⃣ Clone the Repo
git clone https://github.com/your-username/youtube-summarizer.git
cd youtube-summarizer

2️⃣ Install Dependencies
npm install

3️⃣ Setup Firebase

Go to Firebase Console
.

Create a new project.

Enable Authentication (Google / Email).

Enable Firestore Database.

Get your Firebase config (apiKey, authDomain, etc).

Create a file .env.local in your root folder:

VITE_FIREBASE_API_KEY=your-firebase-api-key
VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=your-sender-id
VITE_FIREBASE_APP_ID=your-app-id
VITE_FIREBASE_MEASUREMENT_ID=your-measurement-id
VITE_API_BASE_URL=http://localhost:5000/api

4️⃣ Backend (Optional if API is separate)

Go into server/ folder (if included) → install & run Express server:

cd server
npm install
npm run dev


This server handles Hugging Face summarization + DB updates.

5️⃣ Start Frontend
npm run dev


App will run at 👉 http://localhost:5173

🎯 Usage

Login using Firebase (Google/email).

Paste a YouTube URL into the input box.

Click Get Summary → wait a few seconds.

Copy, save, or delete the summary.

Check your History Page for past summaries.

🧠 Hugging Face Models

By default, the backend uses:

facebook/bart-large-cnn
 → long-form summaries.

google/pegasus-xsum
 → shorter summaries.

You can swap models in the backend easily.
