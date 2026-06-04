# Restaurant Menu Q&A - Multi-Agent RAG System
## Complete Project Documentation

---

## 1. PROJECT OVERVIEW

This is an **AI-powered restaurant menu assistant** for The Royal Kitchen. Customers can browse menus, ask about allergens/nutrition/spice, place orders, and get recommendations through a conversational interface.

**Core Pattern**: Multi-Agent Retrieval-Augmented Generation (RAG)
- 5 specialised AI agents orchestrated via LangGraph
- Retrieves real menu data from ChromaDB before generating responses
- Every response scored for accuracy (faithfulness, relevance, coverage)
- Full order management with loyalty program

---

## 2. SYSTEM ARCHITECTURE

```
USER (Browser)
    |
    v
STREAMLIT FRONTEND (app.py)
    |  - Login, Chat, Orders, Analytics pages
    |  - Real-time pipeline animation
    |  - Star rating feedback
    v
LANGGRAPH WORKFLOW ENGINE (graph/workflow.py)
    |  - StateGraph manages agent pipeline
    |  - Passes state: {query, context, response, metrics}
    |
    +---> SUPERVISOR AGENT (agents/supervisor.py)
    |     - Classifies intent: menu_query / order / greeting
    |     - Routes to correct pipeline
    |     - Uses: gemini-2.5-flash (temperature=0)
    |
    +---> RETRIEVER AGENT (agents/retriever.py)
    |     - Converts query to 768-dim vector (text-embedding-004)
    |     - Queries ChromaDB for top-10 similar items
    |     - Returns structured context + metadata
    |
    |
    |
    +---> SPECIALIST AGENT (agents/specialist.py)
    |     - Generates grounded response using ONLY retrieved context
    |     - Uses: Gemini 2.5 Flash (temp=0.2, max_tokens=4096)
    |     - Lists ALL matching dishes, adds order prompt
    |
    |
    +---> VALIDATOR AGENT (agents/validator.py)
    |     - Compare RESPONSE against SOURCE
    |     - Returns PASS/FAIL + confidence score
    |
    +---> ACCURACY CHECKER (agents/accuracy_checker.py)
          - Scores: Faithfulness, Relevance, Coverage
          - Logs to SQLite (accuracy_log.db)
          - Returns log_id for user feedback

DATA LAYER:
  - ChromaDB (chroma_db/) -> Vector store for menu items
  - menu_data.json -> Original menu data
  - orders.db -> Orders + users SQLite
  - accuracy_log.db -> Query logs + ratings SQLite
  - text-embedding-004 ->  embedding model from vertex-ai(FREE)
```

---

## 3. TECHNOLOGY STACK & ALTERNATIVES

### 3.1 LLM Backend: GCP Vertex AI (Gemini 2.5 Flash)
**What it does**: Natural language understanding and response generation
**Used by**: Supervisor, Specialist, Accuracy Checker agents
**Why chosen**: Enterprise-grade, managed, scalable, GCP-native

| Alternative | Pros | Cons |
|------------|------|------|
| OpenAI GPT-4 | Excellent quality | Expensive, US data residency |
| AWS Bedrock (Claude) | Good quality | Different cloud ecosystem |
| Azure OpenAI | Enterprise features | Microsoft lock-in |
| Local Llama 3 | Free, private | Needs GPU, lower quality |
| Cohere | Good for search | Less versatile |

### 3.2 Vector Database: ChromaDB
**What it does**: Stores menu items as vectors, enables semantic search
**Why chosen**: Free, lightweight, Python-native, perfect for single-restaurant scale

| Alternative | Pros | Cons |
|------------|------|------|
| Pinecone | Managed, scalable | Paid, cloud dependency |
| Weaviate | Full-featured | Complex setup |
| FAISS | Fast (Facebook) | No built-in persistence |
| Milvus | Distributed | Heavy infrastructure |
| Qdrant | Fast (Rust) | Needs separate server |
| pgvector | PostgreSQL ext. | Needs PostgreSQL |

### 3.3 Embedding Model: text-embedding-004
**What it does**: Converts text to 768-dimensional vectors for similarity search
**Why chosen**: FREE, runs from vertex-ai api, fast, good quality for menus

| Alternative | Pros | Cons |
|------------|------|------|
| OpenAI text-embedding-3 | Higher quality (1536d) | Paid per call |
| BGE-large | Better quality | Larger, slower |
| Cohere Embed | Good quality | Paid |
| E5-large | Strong performance | Heavier model |

### 3.4 Agent Framework: LangGraph
**What it does**: Orchestrates 5 agents in a directed graph workflow
**Why chosen**: Best for multi-agent state management, supports cycles, visual

| Alternative | Pros | Cons |
|------------|------|------|
| LangChain Agents | Popular | No graph-based flow |
| CrewAI | Easy multi-agent | Less flow control |
| AutoGen (Microsoft) | Multi-agent chat | Complex setup |
| Custom Python | Full control | Build from scratch |
| Haystack | Pipeline-based | Less agent support |

### 3.5 Frontend: Streamlit
**What it does**: Web UI with chat interface, dashboard, real-time updates
**Why chosen**: Fastest development, Python-native, built-in chat components

| Alternative | Pros | Cons |
|------------|------|------|
| Gradio | ML-focused | Less UI control |
| React + FastAPI | Production-grade | 10x more dev time |
| Flask + HTML | Lightweight | Build UI from scratch |
| Chainlit | Chat-focused | Newer ecosystem |
| Next.js + API | Modern web stack | Non-Python, complex |

### 3.6 Database: SQLite
**What it does**: Stores orders, user data, accuracy logs
**Why chosen**: Zero setup, file-based, Python built-in

| Alternative | Pros | Cons |
|------------|------|------|
| PostgreSQL | Full RDBMS, concurrent | Needs server |
| MongoDB | Flexible schema | Needs server |
| Firebase | Real-time, managed | Cost, dependency |
| Redis | In-memory, fast | Not persistent |
| DynamoDB | AWS managed | Different ecosystem |

---

## 4. DETAILED WORKFLOW

### Step-by-Step Flow:

**Step 1: User Input** (app.py)
- User types: "Show me spicy vegetarian dishes under 300"
- OR clicks a service button (Spice → Spicy)
- Streamlit captures and passes to run_query()

**Step 2: Pipeline Animation** (app.py)
- Real-time visual pipeline: Supervisor → Retriever → Validator → specialist → Accuracy
- Each step highlighted as active/done

**Step 3: Supervisor Agent** (agents/supervisor.py)
- Receives raw query
- Calls Gemini LLM to classify intent
- Returns: {intent: "menu_query", route: "retriever"}
- If order intent → different flow for order processing

**Step 4: Retriever Agent** (agents/retriever.py)
- Converts query to 768-dim vector using text-embedding-004
- Queries ChromaDB: top_k=15, threshold=0.2
- For each result returns: dish_name, price, cuisine, rating, allergens, dietary_tags, spice_level, calories, similarity_score
- Assembles structured context string with [Source N] references


**Step 5: Specialist Agent** (agents/specialist.py)
- Receives: query + validated context + intent
- Constructs detailed prompt with strict rules
- Calls Gemini LLM (temp=0.2, max_tokens=4096)
- Rules enforce: list ALL items, no hallucination, cite sources
- Appends: "Would you like to order?"

**Step 6: Validator Agent** (agents/validator.py)
- Compare RESPONSE against SOURCE
- Validates: Are results relevant? Data complete?
- Returns: {decision: "PASS", confidence: 85}
- If FAIL → response includes warning

**Step 7: Accuracy Checker** (agents/accuracy_checker.py)
- Calls Gemini twice more for scoring:
  a) Faithfulness score (0-100): Claims vs source data
  b) Relevance score (0-100): Does it answer the question?
- Calculates source_coverage (items cited / items retrieved)
- Gets validation_confidence from validator
- Weighted overall = 0.4*faith + 0.3*rel + 0.2*cov + 0.1*val
- Determines confidence level: HIGH/MEDIUM/LOW
- Logs everything to accuracy_log.db
- Returns metrics + log_id

**Step 8: Display** (app.py)
- Shows formatted response in chat bubble
- Shows pipeline animation (all green)
- Shows metrics card (accuracy %, confidence badge)
- Shows star rating bar (1-5)
- Stores in session state for history

**Step 9: Feedback** (app.py)
- User clicks star rating
- Calls accuracy_agent.record_user_feedback(log_id, rating)
- Updates accuracy_log.db with user_rating
- Shows permanent "Thank you" card
- Rating appears in sidebar + analytics

---

## 5. AGENT DETAILS

### 5.1 Supervisor Agent
- **File**: agents/supervisor.py
- **LLM**: Gemini 2.5 Flash, temperature=0
- **Purpose**: Intent classification and routing
- **Intents**: menu_query, order, greeting, order_history, allergen_check
- **Critical for**: Ensuring queries go through the right pipeline

### 5.2 Retriever Agent
- **File**: agents/retriever.py
- **Technology**: ChromaDB + text-embedding-004
- **Process**: Text → Vector (768d) → Cosine Similarity → Top-K
- **Enhancement**: min(top_k, 10) ensures enough items retrieved
- **Enhancement**: threshold - 0.1 makes search less restrictive
- **Output**: Structured context with [Source N] references


### 5.3 Specialist (Generator) Agent
- **File**: agents/specialist.py
- **LLM**: Gemini 2.5 Flash, temperature=0.2, max_tokens=4096
- **Key rules in prompt**:
  - "List EVERY dish from context"
  - "Do NOT show only 1 or 2 items"
  - "Include dish name, cuisine, price, rating, dietary tags, allergens"
  - "Always add order suggestion at end"

  ### 5.4 Validator Agent
- **File**: agents/validator.py
- **Purpose**: Check LLM RESPONSE by comparing it against SOURCE
- **Checks**: Relevance, completeness, data integrity
- **Output**: PASS/FAIL + confidence score (0-100)

### 5.5 Accuracy Checker Agent
- **File**: agents/accuracy_checker.py
- **Scoring weights** (configurable in config.py):
  - Faithfulness: 40% (LLM-scored)
  - Relevance: 30% (LLM-scored)
  - Source Coverage: 20% (algorithmic)
  - Validation: 10% (from validator)
- **Confidence thresholds**:
  - >= 80% → HIGH (green)
  - >= 50% → MEDIUM (yellow)
  - < 50% → LOW (red)

---

## 6. KEY FEATURES

### 6.1 Interactive Service Pickers
Instead of auto-sending queries, users choose sub-categories:

| Service | Options |
|---------|---------|
| Allergen Check | Dairy-Free, Nut-Free, Gluten-Free, Vegan, Low-Cal, No Allergens |
| Spice Levels | Mild, Medium, Spicy, Extra Spicy (exact-match queries) |
| Nutrition Info | Under 300/200 cal, High Cal 500+, Veg/Non-Veg Healthy, All |
| Popular Items | Vegetarian, Non-Vegetarian, All Categories |

### 6.2 Order Management
- Place orders through chat: "I want to order Paneer Tikka"
- Special Thali combo: 6 items at Rs.299 (bypasses LLM)
- Confirm flow: Shows items → User types "confirm" → Receipt
- Loyalty: 3 orders → 10% discount automatically

### 6.3 Real-Time Accuracy Metrics
- Every response gets a metrics card with:
  - Overall accuracy percentage
  - Confidence badge (HIGH/MEDIUM/LOW)
  - Faithfulness, Relevance, Coverage scores
  - Number of sources used

### 6.4 Permanent User Feedback
- Star rating (1-5) per response
- Saved to SQLite permanently
- Shows "Thank you" card (persists on page rerun)
- Displayed in sidebar "Recent Feedback" section
- Aggregated in Analytics dashboard

### 6.5 Real-Time Pipeline Animation
- Visual step-by-step: Supervisor → Retriever → Validator → Generator → Accuracy
- Green (done), Orange (active), Grey (pending)
- Shows user the AI is working through stages

---

## 7. DATABASE SCHEMA

### accuracy_log.db — accuracy_logs table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment ID |
| timestamp | DATETIME | When query was made |
| query | TEXT | User's question |
| response | TEXT | AI's response |
| faithfulness_score | FLOAT | 0-100% |
| relevance_score | FLOAT | 0-100% |
| confidence_level | TEXT | HIGH/MEDIUM/LOW |
| user_rating | INTEGER | 1-5 stars (nullable) |
| sources_used | TEXT (JSON) | List of source dishes |
| validation_result | TEXT | PASS/FAIL |
| source_coverage | FLOAT | 0-100% |
| overall_accuracy | FLOAT | Weighted 0-100% |

### orders.db — users & orders tables
| users | orders |
|-------|--------|
| user_id (PK) | order_id (PK) |
| username | user_id (FK) |
| total_orders | items (JSON) |
| total_spent | subtotal |
| is_loyalty_member | discount |
| created_at | final_amount |
| | status |
| | timestamp |

---

## 8. HOW RAG WORKS

### Without RAG:
```
User: "Vegan dishes?"
LLM: *Invents random dishes* → HALLUCINATION
```

### With RAG (Our System):
```
User: "Vegan dishes?"
  → RETRIEVE: ChromaDB finds 15 real vegan menu items
  → AUGMENT: Add these 15 items as context to LLM prompt
  → GENERATE: LLM responds using ONLY the real menu data
  → Result: Accurate dishes with real prices
```

### Why RAG is Essential:
1. Menu data changes (prices, availability)
2. Allergen accuracy is a safety matter
3. Zero hallucination — every dish from database
4. Source traceability with [Source N] references

---

## 9. PROJECT DIRECTORY STRUCTURE

```
nipun_final/
|-- app.py                    # Main Streamlit app 
|-- config.py                 # Configuration constants
|-- ingest.py                 # ChromaDB ingestion script
|-- generate_menu_data.py     # Menu JSON generator
|-- requirements.txt          # Dependencies
|
|-- agents/                   # AI Agents
|   |-- supervisor.py         # Intent classification
|   |-- retriever.py          # ChromaDB search
|   |-- validator.py          # Data validation
|   |-- specialist.py         # Response generation
|   |-- accuracy_checker.py   # Accuracy scoring
    |-- order_agent           # stores order
|
|-- graph/
|   |-- workflow.py           # LangGraph StateGraph
|
|-- utils/
|   |-- embeddings.py         # MenuVectorStore wrapper
|
|-- db/
|   |-- sqlite_logger.py      # AccuracyLogger class
|   |-- order_manager.py      # OrderManager class
|
|-- data/
|   |-- menu_data.json        # Menu items (500+)
|   |-- chroma_db/            # Vector store
|   |-- orders.db             # Orders database
|   |-- accuracy_log.db       # Metrics database
|
|-- models/
    |-- text-embedding-004/     # Embedding model
```

---

## 10. CONFIGURATION (config.py)

| Parameter | Value | Description |
|-----------|-------|-------------|
| PROJECT_ID | GCP project ID | For Vertex AI |
| LOCATION | us-central1 | Vertex AI region |
| LLM_MODEL | gemini-1.5-flash | LLM model |
| TOP_K | 10 | Default retrieval count |
| SIMILARITY_THRESHOLD | 0.3 | Min similarity |
| WEIGHT_FAITHFULNESS | 0.4 | 40% in accuracy |
| WEIGHT_RELEVANCE | 0.3 | 30% in accuracy |
| WEIGHT_COVERAGE | 0.2 | 20% in accuracy |
| WEIGHT_VALIDATION | 0.1 | 10% in accuracy |
| HIGH_CONFIDENCE | 80 | >= 80 = HIGH |
| MEDIUM_CONFIDENCE | 50 | >= 50 = MEDIUM |

---

## 11. SUMMARY

This project implements a **production-ready AI restaurant assistant** using:
- **Multi-Agent RAG** for accurate, grounded responses
- **GCP Vertex AI Gemini** for enterprise LLM
- **LangGraph** for agent orchestration
- **ChromaDB** for semantic search
- **Streamlit** for rapid UI development
- **SQLite** for persistent storage

The architecture is modular, scalable, and designed as a **white-label solution** deployable for any restaurant.
