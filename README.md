# AI Agent with Knowledge Graph Integration

This project demonstrates an advanced AI agent system that combines LangGraph workflows with Neo4j knowledge graphs for intelligent product querying and analysis. The system showcases human-in-the-loop interactions, real-time web search capabilities, and sophisticated graph-based data processing.

## 🏗️ Project Architecture

### Core Components

1. **LangGraph Agent System** - Multi-modal AI agent with tool integration
2. **Neo4j Knowledge Graph** - Product data with relationships and NER-extracted entities
3. **Human-in-the-Loop Workflow** - Interactive decision making for tool execution
4. **Web Search Integration** - Real-time information retrieval via Tavily API
5. **Data Pipeline** - CSV to Knowledge Graph ingestion with spaCy NER

## 📁 File Structure

```
interview/
├── main.ipynb                           # Basic LangGraph agent with Tavily search
├── main-interrupt.ipynb                 # Agent with human interrupt functionality
├── main-interrupt-with-productgraph.ipynb  # Full system with Neo4j integration
├── ingest.py                            # Data pipeline: CSV → Neo4j Knowledge Graph
├── products.csv                         # Product dataset (1000+ products)
├── Query.md                            # Advanced Cypher query documentation
└── venv/                               # Python virtual environment
```

## 🚀 Features

### 1. Intelligent Product Querying
- **Natural Language Queries**: Ask questions about products in plain English
- **Graph-Based Search**: Leverage Neo4j relationships for complex queries
- **Multi-Filter Support**: Search by category, color, price range, availability
- **Brand Analytics**: Aggregate product data by brand with organization mentions

### 2. Human-in-the-Loop Workflow
- **Permission-Based Tool Execution**: Human approval required before tool calls
- **Interactive Decision Making**: Real-time human input during agent execution
- **Graceful Cancellation**: Handle tool call rejections elegantly

### 3. Advanced Data Processing
- **Named Entity Recognition**: Extract organizations from product descriptions using spaCy
- **Relationship Mapping**: Create rich connections between products, brands, categories
- **Error Handling**: Comprehensive logging and error recovery

### 4. Real-Time Web Search
- **Tavily Integration**: Advanced web search capabilities
- **Context-Aware Queries**: Intelligent search query generation
- **Structured Results**: Formatted search results with source attribution

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.11+
- Neo4j Database (local or cloud)
- OpenAI API Key
- Tavily API Key

### Installation

1. **Clone and Navigate**
   ```bash
   git clone https://github.com/datandleorg/text-to-cypher.git
   cd text-to-cypher
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   # Or install manually:
   pip install langgraph langchain openai dotenv langchain_tavily neo4j spacy pandas py2neo
   ```

4. **Download spaCy Model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Environment Configuration**
   Create a `.env` file:
   ```env
   OPENAI_API_KEY=your_openai_api_key
   TAVILY_API_KEY=your_tavily_api_key
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_neo4j_password
   ```

6. **Setup Neo4j Database**
   - Start Neo4j instance
   - Run the data ingestion pipeline:
   ```bash
   python ingest.py
   ```

## 📊 Data Schema

### Neo4j Graph Structure

```
Node Types:
├── Product (name, description, price, currency, stock, ean, color, size, availability, internal_id)
├── Brand (name)
├── Category (name)
└── Organization (name) [NER-extracted]

Relationships:
├── (Product)-[:HAS_BRAND]->(Brand)
├── (Product)-[:BELONGS_TO]->(Category)
└── (Product)-[:MENTIONS]->(Organization)
```

### Product Dataset
- **1000+ Products** across multiple categories
- **Rich Metadata**: Price, color, size, availability, EAN codes
- **Brand Information**: Product-to-brand relationships
- **Category Classification**: Hierarchical product organization

## 🎯 Usage Examples

### 1. Basic Agent Interaction
```python
# Simple conversation with web search
stream_graph("Research ETF funds related to oil in India")
```

### 2. Product Graph Queries
```python
# Query products with human approval
stream_graph("Find all red products in the Electronics category under $500")
```

### 3. Advanced Analytics
```python
# Brand analysis with organization mentions
stream_graph("Which brands have the most products in stock in the Kitchen category?")
```

## 🔧 Advanced Features

### Human Interrupt Workflow
The system implements a sophisticated human-in-the-loop pattern:

1. **Agent Decision**: AI determines if tools are needed
2. **Human Approval**: System requests permission before tool execution
3. **Conditional Execution**: Tools run only with human consent
4. **Graceful Handling**: Proper cleanup if tools are rejected

### Cypher Query Generation
- **Few-Shot Learning**: Examples guide query generation
- **Schema-Aware**: Queries respect graph structure
- **Safety Checks**: Basic validation before execution
- **Error Handling**: Graceful failure with informative messages

### Memory and State Management
- **Conversation Memory**: Maintains context across interactions
- **State Persistence**: Checkpoint-based state management
- **Thread Management**: Isolated conversation threads

## 📈 Performance Considerations

### Query Optimization
- **Indexed Properties**: EAN-based product uniqueness
- **Relationship Traversal**: Efficient graph navigation
- **Result Limiting**: Top-N results for performance
- **Optional Matching**: Graceful handling of missing data

### Error Handling
- **Comprehensive Logging**: Detailed execution tracking
- **Graceful Degradation**: Continue processing despite individual failures
- **Connection Management**: Proper database connection handling
- **Resource Cleanup**: Memory and connection cleanup

## 🔍 Query Examples

### Simple Product Search
```cypher
MATCH (p:Product)
WHERE toLower(p.color) = "red"
RETURN p.name AS Product, p.price AS Price
```

### Brand Analytics
```cypher
MATCH (c:Category {name: "Electronics"})<-[:BELONGS_TO]-(p:Product)-[:HAS_BRAND]->(b:Brand)
WHERE p.price < 500 AND toLower(p.availability) = "in_stock"
RETURN b.name AS Brand, count(p) AS ProductCount
ORDER BY ProductCount DESC
```

### Complex Filtering
```cypher
MATCH (p:Product)-[:HAS_BRAND]->(b:Brand)
WHERE p.color = "Blue" 
  AND p.price >= 100 
  AND p.price <= 1000
  AND p.availability IN ["in_stock", "limited_stock"]
RETURN b.name, collect(p.name) AS Products
```

## 🚨 Troubleshooting

### Common Issues

1. **Neo4j Connection Failed**
   - Verify Neo4j is running
   - Check connection credentials
   - Ensure port 7687 is accessible

2. **spaCy Model Not Found**
   - Run: `python -m spacy download en_core_web_sm`
   - Verify model installation

3. **API Key Errors**
   - Check `.env` file configuration
   - Verify API key validity
   - Ensure proper environment loading

4. **Memory Issues**
   - Monitor conversation thread count
   - Clear checkpoints periodically
   - Restart kernel if needed

## 🔮 Future Enhancements

- **Vector Search Integration**: Semantic product search
- **Real-Time Updates**: Live data synchronization
- **Advanced Analytics**: Trend analysis and insights
- **Multi-Modal Support**: Image and text processing
- **API Endpoints**: RESTful service deployment
- **Dashboard Interface**: Web-based interaction

## 📚 Dependencies

### Core Libraries
- `langgraph`: Workflow orchestration
- `langchain`: LLM integration
- `neo4j`: Graph database driver
- `spacy`: Natural language processing
- `pandas`: Data manipulation

### API Integrations
- `openai`: GPT-4 language model
- `langchain_tavily`: Web search capabilities

### Data Processing
- `py2neo`: Neo4j Python client
- `python-dotenv`: Environment management

## 📄 License

This project is part of a learning portfolio and is intended for educational purposes.

---

**Note**: This system demonstrates advanced AI agent patterns with knowledge graph integration, showcasing real-world applications of LangGraph, Neo4j, and human-in-the-loop workflows.
