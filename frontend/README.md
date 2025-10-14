# Text Analyzer Frontend

A modern React frontend for the Text Analyzer application built with Vite and styled with inline CSS (Tailwind-inspired).

## Features

- **Modern UI**: Clean, professional design with responsive layout
- **Text Analysis**: Real-time text analysis with comprehensive statistics
- **Sentiment Analysis**: Visual sentiment indicators with emojis
- **Example Text**: Quick test buttons for different sentiment types
- **Loading States**: Smooth loading animations during API calls
- **Error Handling**: User-friendly error messages
- **Responsive Design**: Works perfectly on desktop and mobile devices

## Tech Stack

- **React 18** - Modern React with hooks
- **Vite** - Fast build tool and dev server
- **Axios** - HTTP client for API calls
- **Inline CSS** - Tailwind-inspired styling without dependencies

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- Backend server running on http://localhost:8000

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm run dev
   ```

3. Open your browser and visit http://localhost:5173

### Build for Production

```bash
npm run build
```

## Usage

1. **Enter Text**: Type or paste your text in the large textarea
2. **Use Examples**: Click the example buttons to test with sample texts:
   - 😊 Positive - Happy, optimistic text
   - 😐 Neutral - Balanced, factual text  
   - 😞 Negative - Critical, pessimistic text
3. **Analyze**: Click "Analyze Text" to get comprehensive analysis
4. **View Results**: See word count, character count, sentence count, reading time, and sentiment

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000/api/analyze` and expects:

**Request:**
```json
{
  "text": "Your text here"
}
```

**Response:**
```json
{
  "word_count": 10,
  "char_count": 50,
  "sentence_count": 2,
  "reading_time": 0.05,
  "sentiment": "positive"
}
```

## Features Overview

### Input Section
- Large, resizable textarea with focus states
- Example text buttons for quick testing
- Clear, prominent analyze button
- Loading state with spinner animation

### Results Display
- **Word Count**: Number of words in the text
- **Character Count**: Number of characters (excluding spaces)
- **Sentence Count**: Number of sentences detected
- **Reading Time**: Estimated reading time in minutes (200 words/min)
- **Sentiment**: Visual sentiment analysis with emojis:
  - 😊 Positive (green)
  - 😐 Neutral (gray)
  - 😞 Negative (red)

### Responsive Design
- Mobile-first approach
- Flexible grid layout for results
- Optimized typography for all screen sizes
- Touch-friendly button sizes

### Error Handling
- Connection errors when backend is unavailable
- API error messages with details
- Input validation for empty text
- Graceful fallbacks for all error states

## Development

### Project Structure
```
src/
├── App.jsx          # Main application component
├── App.css          # Component-specific styles
├── index.css        # Global styles
└── main.jsx         # Application entry point
```

### Key Components

- **App.jsx**: Main component with all functionality
- State management for text, analysis results, loading, and errors
- API integration with axios
- Responsive UI with inline styles

### Styling Approach

- Inline styles with Tailwind-inspired color palette
- CSS custom properties for consistency
- Responsive design with media queries
- Smooth animations and transitions
- Accessibility-focused focus states

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

This project is part of the AI Interview Prep application.