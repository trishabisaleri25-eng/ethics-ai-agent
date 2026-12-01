# AI Ethics Compliance Agent

Built by **Trisha J**

## What is this?

This is a tool that reads an AI product document and tells you if the product follows AI ethics and AI governance rules.

You upload a document (like a product spec or a policy), ask a question, and the agent gives you a clear answer with the risks it found and what to fix.

## What it covers

### AI Ethics

The agent checks the document for common ethical problems in AI systems:

- **Bias and fairness** - Does the AI treat some groups of people unfairly because of gender, age, race or background?
- **Privacy** - What personal data is collected, and is more data collected than needed?
- **Transparency** - Are people told that an AI is making or helping with decisions about them?
- **Human oversight** - Does a real person check important decisions, or does the AI decide alone?
- **Accountability** - Who is responsible when the AI gets something wrong? Can people appeal a decision?

### AI Governance

The agent compares the document against well known rules and frameworks:

- **EU AI Act** - Checks if the system is "high-risk" (for example in hiring or healthcare) and what the law expects from high-risk systems
- **Google Responsible AI Principles** - Focus on privacy and safe use of data
- **Microsoft Responsible AI Standard** - Focus on accountability and automated decisions

The agent also has a review step built in. It scores its own answer, tries again if the answer is weak, and has a human approval point before the final answer is shown. This follows the same idea that good AI governance asks for: AI should be checked, not trusted blindly.

## How it works

The agent follows 5 steps:

1. **Planner** - Reads your question and document and picks the frameworks that apply
2. **Reviewer** - Checks the document against those frameworks
3. **Evaluator** - Gives the review a score from 0 to 10. If the score is below 6 it goes back to the Reviewer (up to 3 times)
4. **Human approval** - A checkpoint before the final answer
5. **Reporter** - Writes a short final answer with the key risks and top 3 actions

## Built with

- Python
- LangGraph and LangChain
- Google Gemini
- Streamlit

## How to run it

1. Install the packages

   ```
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Get a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey) and make a file called `.env` in the project folder:

   ```
   GOOGLE_API_KEY=your_key_here
   ```

3. Start the app

   ```
   streamlit run app.py
   ```

4. Open http://localhost:8501 in your browser

## How to use it

1. Upload a PDF or TXT file from the sidebar. You can try the sample file `agent/test_file.txt`, which describes a made-up hiring tool.
2. Pick a suggested question or type your own.
3. Read the answer and ask follow-up questions if you want.

Example questions:

- Is this product compliant with the EU AI Act?
- What bias risks exist in this AI system?
- What are the main privacy risks in this document?
- Does this system require human oversight?
- Is this considered a high-risk AI system?

## Project files

- `app.py` - The web app
- `main.py` - Command line version
- `agent/nodes.py` - The 5 steps of the agent
- `agent/graph.py` - Connects the steps together
- `agent/state.py` - Data shared between the steps
- `agent/ingestion.py` - Reads and searches the uploaded document

## Note

The answers help with a first review of an AI product. They are not legal advice.
