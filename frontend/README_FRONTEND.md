Frontend quick start

1. cd frontend
2. npm install
3. copy .env.local.example to .env.local and edit if needed
4. npm run dev

The frontend is a minimal Next.js app that calls `/api/search` on the same host. If your backend runs on 127.0.0.1:8000, you can either set `NEXT_PUBLIC_BACKEND_URL` accordingly and change API calls to use that base URL, or run a reverse proxy.
