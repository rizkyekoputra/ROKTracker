# RokTracker Web Dashboard - Frontend

Modern React web application for viewing RokTracker scan data.

## Quick Start

### Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at `http://localhost:3000`

**Note**: Make sure the backend server is running at `http://localhost:8080`

### Build for Production

```bash
npm run build
```

Output will be in `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## Technology Stack

- React 18
- TypeScript
- Vite
- TailwindCSS
- DaisyUI
- React Query
- React Router
- Recharts

## Project Structure

```
src/
├── components/      # Reusable UI components
│   └── Layout/      # Layout components
├── pages/          # Page components (routes)
├── services/       # API and WebSocket services
├── utils/          # Utility functions
├── App.tsx         # Main app component with routing
├── main.tsx        # Entry point
└── index.css       # Global styles
```

## Environment Variables

Create `.env` file:

```env
VITE_API_URL=http://localhost:8080
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## API Configuration

The frontend communicates with the FastAPI backend:
- Development: `http://localhost:8080` (via Vite proxy)
- Production: Same origin (served by FastAPI)

WebSocket URL is automatically derived from API URL.

## Features

- Real-time data updates via WebSocket
- Responsive design (mobile/tablet/desktop)
- Dark/Light theme toggle
- Data tables with sorting/filtering/pagination
- Interactive charts and visualizations
- Auto-refresh every 30 seconds

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Development Tips

1. **Hot Reload**: Changes are reflected immediately
2. **React Query DevTools**: Inspect query state (press F12)
3. **Network Tab**: Monitor API calls and WebSocket
4. **Console**: Check for errors and WebSocket messages

## Troubleshooting

### Cannot connect to API

Ensure backend is running:
```bash
python webserver.py
```

### Port 3000 in use

Change port in `vite.config.ts`:
```typescript
server: {
  port: 3001,
}
```

### Dependencies issues

Clear cache and reinstall:
```bash
rm -rf node_modules package-lock.json
npm install
```

## License

Same as RokTracker main project.
