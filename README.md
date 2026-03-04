# 🤖 Chatbot with Memory

A conversational AI chatbot powered by OpenAI's GPT-4o Mini with persistent memory. The bot remembers the entire conversation history and saves it locally between sessions.

## Features

- **Persistent Memory**: All conversations are saved to a local JSON file (`conversation_history.json`) and persist across sessions
- **GPT-4o Mini**: Uses OpenAI's efficient GPT-4o Mini model for responses
- **Gradio Interface**: Clean, user-friendly web interface built with Gradio
- **Conversation Management**: Clear conversation history or reload previous conversations
- **Timestamp Tracking**: Each message is timestamped for reference

## Project Structure

```
Chatbot_with_Memory/
├── backend/
│   └── src/
│       └── main.py          # Core chatbot logic with memory management
├── frontend/
│   └── frontend.py          # Gradio web interface
├── keys/
│   └── .env                 # API keys (OpenAI)
├── requirements.txt         # Python dependencies
└── conversation_history.json # Persisted conversation data
```

## Prerequisites

- Python 3.8+
- OpenAI API Key

## Installation

1. **Clone or download the project**

2. **Create a virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your API key**:
   - Create a file `keys/.env` if it doesn't exist
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=your_api_key_here
     ```

## Usage

Run the frontend application:

```bash
python frontend/frontend.py
```

The Gradio interface will launch automatically in your browser at `http://localhost:7860`

### Available Actions

- **Send Message**: Type a message and press Enter or click "Send"
- **🗑️ Clear Conversation**: Wipe both in-memory and saved conversation history
- **🔄 Reload History from File**: Reload previously saved conversations from disk

## How It Works

### Backend (`backend/src/main.py`)

- Uses **LangChain** with OpenAI's GPT-4o Mini model
- Maintains a **ConversationBufferMemory** that includes all previous messages in context
- Saves each conversation turn to `conversation_history.json` with timestamps
- Loads conversation history from file on startup to restore context

### Frontend (`frontend/frontend.py`)

- Built with **Gradio** for an intuitive web interface
- Displays conversation as a chat dialog
- Provides buttons to clear memory or reload history
- Automatically loads saved conversation history on app start

## Key Architecture

The chatbot uses a **dual-memory** approach:

1. **In-Process Buffer**: Stores current session messages for LLM context
2. **File Persistence**: Saves all conversations to JSON for long-term storage and recovery

This ensures:
- Fast context retrieval during conversation
- Permanent conversation history
- Ability to resume conversations across sessions

## Dependencies

Main packages (see `requirements.txt` for full list):

- **langchain** & **langchain-openai**: LLM integration
- **gradio**: Web interface
- **python-dotenv**: Environment variable management
- **openai**: API access
- **fastapi**: Backend framework
- **aiohttp**: Async HTTP client

## Configuration

All configuration is managed via environment variables in `keys/.env`:

- `OPENAI_API_KEY`: Your OpenAI API key (required)

## Notes

- Conversation history is stored in `conversation_history.json` in the project root
- Each message includes a timestamp in ISO format
- The model temperature is set to 0.7 for balanced creativity and coherence
- To start fresh, delete `conversation_history.json` or use the "Clear Conversation" button

## License

[Add your license here]

## Support

For issues or questions, please refer to the project documentation or contact the maintainers.
