# Interlocutor

A structured chatbot framework for conducting conversations in stages. Instead of free-form chatbot responses, Interlocutor guides conversations through defined stages, each with a specific goal.

## Features

- **Structured Conversations**: Define conversation flows as a series of stages
- **Multiple Goal Types**: Support for data collection, confirmations, selections, computations, and presentations
- **Conditional Branching**: Stages can determine the next stage based on context
- **LangChain Integration**: Built-in support for LangChain LLMs and conversation memory
- **Validation**: Input validation with configurable retry logic
- **Context Management**: Maintain conversation state across stages

## Installation

### From source

```bash
git clone https://github.com/yourusername/interlocutor.git
cd interlocutor
pip install -e .
```

### From PyPI (when published)

```bash
pip install interlocutor
```

## Usage

```python
from interlocutor import Session, CollectDataStage, ConfirmationStage, PresentationStage

# Create a session
session = Session(session_id="demo", description="Customer onboarding")

# Add stages
session.add_stage(
    CollectDataStage(
        stage_id="name",
        description="Collect customer name",
        prompt_template="What is your name?",
    )
).add_stage(
    CollectDataStage(
        stage_id="email",
        description="Collect customer email",
        prompt_template="What is your email address?",
    )
).add_stage(
    ConfirmationStage(
        stage_id="confirm",
        description="Confirm information",
        prompt_template="Is this information correct?\nName: {name}\nEmail: {email}",
    )
).add_stage(
    PresentationStage(
        stage_id="complete",
        description="Show completion message",
        presentation_template="Thank you, {name}! Your account has been created.",
    )
)

# Start the conversation
prompt = session.start()
print(prompt)  # "What is your name?"

# Process user input
response = session.process_input("John Doe")
print(response["message"])  # "What is your email address?"

# Continue the conversation...
```

## Development

### Setup development environment

```bash
# Clone the repository
git clone https://github.com/yourusername/interlocutor.git
cd interlocutor

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"
```

### Running tests

```bash
pytest
```

### Code formatting and linting

```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy interlocutor
```

## Project Structure

```
interlocutor/
├── interlocutor/          # Main package directory
│   └── __init__.py        # Package initialization
├── tests/                 # Test directory (to be created)
├── pyproject.toml         # Package configuration
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
