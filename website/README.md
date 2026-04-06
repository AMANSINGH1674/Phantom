# PHANTOM Website

Marketing site and live playground for the PHANTOM federated RAG system.

## Stack

- Next.js 16 (App Router)
- React 19
- Tailwind CSS v4
- shadcn/ui v4
- Framer Motion v12
- Recharts 3

## Development

```bash
npm install
npm run dev
```

Opens at `http://localhost:3000`.

## Backend Connection

The live demo playground connects to the PHANTOM FastAPI backend. By default it expects `http://localhost:8000`.

To override:

```bash
NEXT_PUBLIC_API_URL=http://your-host:8000 npm run dev
```

Start the backend first:

```bash
cd .. && phantom serve --port 8000
```

## Pages

| Section | Description |
|---------|-------------|
| Hero | Animated intro with key stats |
| Features | Eight core capabilities |
| How It Works | Step-by-step federation flow |
| Privacy Deep Dive | Noise mechanisms and composition |
| Scaling Chart | Performance visualization |
| Architecture | System diagram |
| Quickstart | CLI usage examples |
| Live Demo | Interactive query playground with budget tracking |
| Research | Referenced papers |

## Build

```bash
npm run build
```
