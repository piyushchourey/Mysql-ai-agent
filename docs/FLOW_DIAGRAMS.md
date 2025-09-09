# MySQL Agent System - Flow Diagrams

## 📊 System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        A[Streamlit Web App]
        B[FastAPI REST API]
    end
    
    subgraph "Agent Layer"
        C[Standard MySQL Agent]
        D[LangGraph Agent]
    end
    
    subgraph "Tool Layer"
        E[MySQL Query Tool]
        F[MySQL Schema Tool]
        G[MySQL Inspector Tool]
    end
    
    subgraph "Data Layer"
        H[MySQL Database]
        I[Connection Pool]
    end
    
    subgraph "LLM Layer"
        J[Google Gemini LLM]
        K[Intent Classification]
        L[SQL Generation]
    end
    
    A --> C
    A --> D
    B --> C
    B --> D
    
    C --> E
    C --> F
    C --> G
    D --> E
    D --> F
    D --> G
    
    E --> I
    F --> I
    G --> I
    I --> H
    
    C --> J
    D --> J
    J --> K
    J --> L
```

---

## 🔄 Standard MySQL Agent Workflow

```mermaid
flowchart TD
    A[User Input] --> B[Agent Executor]
    B --> C[Tool Selection]
    C --> D[Schema Inspection]
    D --> E[SQL Generation]
    E --> F[Query Execution]
    F --> G[Result Formatting]
    G --> H[Response to User]
    
    F -->|Error| I[Error Handling]
    I --> J[Error Response]
```

---

## 🚀 LangGraph Agent Workflow

```mermaid
flowchart TD
    A[User Input] --> B[Analyze Query]
    B --> C[Inspect Schema]
    C --> D[Generate SQL]
    D --> E[Execute Query]
    E --> F[Format Results]
    F --> G[Response]
    
    E -->|Error| H[Error Handler]
    H --> I[Error Response]
    
    B --> J[LLM Classification]
    C --> K[Schema Analysis]
    D --> L[SQL Validation]
    E --> M[Result Processing]
```

---

## 🧠 Intent Classification Flow

```mermaid
flowchart TD
    A[User Query] --> B[LLM Analysis]
    B --> C{Query Type?}
    
    C -->|retrieval| D[SELECT Queries]
    C -->|aggregation| E[COUNT/SUM Queries]
    C -->|schema| F[DESCRIBE Queries]
    C -->|join| G[JOIN Queries]
    C -->|filter| H[WHERE Queries]
    C -->|general| I[Other Queries]
    
    D --> J[Generate SQL]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

---

## 🗄️ Schema Discovery Process

```mermaid
flowchart TD
    A[Schema Request] --> B[SHOW TABLES]
    B --> C[Get Table List]
    C --> D[For Each Table]
    D --> E[DESCRIBE table_name]
    E --> F[Extract Column Info]
    F --> G[Store Schema Data]
    G --> H{More Tables?}
    H -->|Yes| D
    H -->|No| I[Return Schema Info]
```

---

## ⚠️ Error Handling Flow

```mermaid
flowchart TD
    A[Query Execution] --> B{Success?}
    B -->|Yes| C[Format Results]
    B -->|No| D[Analyze Error]
    
    D --> E{Error Type?}
    E -->|Unknown Column| F[Column Error Handler]
    E -->|Unknown Table| G[Table Error Handler]
    E -->|Syntax Error| H[Syntax Error Handler]
    E -->|Connection Error| I[Connection Error Handler]
    E -->|Other| J[Generic Error Handler]
    
    F --> K[User-Friendly Message]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L[Display Error]
    C --> M[Display Results]
```

---

## 🔧 Tool Selection Logic

```mermaid
flowchart TD
    A[Query Analysis] --> B{Query Intent?}
    
    B -->|Data Retrieval| C[MySQL Query Tool]
    B -->|Schema Info| D[MySQL Schema Tool]
    B -->|Database Overview| E[MySQL Inspector Tool]
    
    C --> F[Execute SQL]
    D --> G[Get Table Structure]
    E --> H[Get Database Stats]
    
    F --> I[Format Results]
    G --> I
    H --> I
```

---

## 📱 User Interface Flow

```mermaid
flowchart TD
    A[User Opens App] --> B[Select Agent Type]
    B --> C[Enter Query]
    C --> D[Submit Query]
    D --> E[Process Query]
    E --> F{Success?}
    
    F -->|Yes| G[Display Results]
    F -->|No| H[Display Error]
    
    G --> I[Show SQL Query]
    G --> J[Show Data Table]
    G --> K[Show Metadata]
    
    H --> L[Show Error Message]
    H --> M[Show Suggestions]
    
    I --> N[User Action]
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O{Continue?}
    O -->|Yes| C
    O -->|No| P[End Session]
```

---

## 🔄 State Management (LangGraph)

```mermaid
stateDiagram-v2
    [*] --> Initialized
    
    Initialized --> Analyzing: User Query
    Analyzing --> SchemaInspection: Query Classified
    SchemaInspection --> SQLGeneration: Schema Retrieved
    SQLGeneration --> QueryExecution: SQL Generated
    QueryExecution --> ResultFormatting: Query Executed
    ResultFormatting --> Completed: Results Formatted
    
    QueryExecution --> ErrorHandling: Execution Failed
    ErrorHandling --> Completed: Error Processed
    
    Completed --> [*]
```

---

## 📊 Data Flow Diagram

```mermaid
flowchart LR
    A[User Input] --> B[Natural Language]
    B --> C[LLM Processing]
    C --> D[Intent Classification]
    D --> E[SQL Generation]
    E --> F[Query Validation]
    F --> G[Database Execution]
    G --> H[Result Processing]
    H --> I[Formatting]
    I --> J[User Display]
    
    K[Schema Info] --> E
    L[Error Info] --> M[Error Display]
    G --> L
```

---

## 🎯 Query Processing Pipeline

```mermaid
pipeline
    stage1[Input Processing] --> stage2[Intent Analysis]
    stage2 --> stage3[Schema Lookup]
    stage3 --> stage4[SQL Generation]
    stage4 --> stage5[Query Validation]
    stage5 --> stage6[Execution]
    stage6 --> stage7[Result Processing]
    stage7 --> stage8[Response Formatting]
```

---

## 🔐 Security Flow

```mermaid
flowchart TD
    A[User Query] --> B[Input Validation]
    B --> C[SQL Injection Check]
    C --> D{Valid?}
    D -->|No| E[Reject Query]
    D -->|Yes| F[Schema Validation]
    F --> G[Execute Query]
    G --> H[Sanitize Results]
    H --> I[Return to User]
    
    E --> J[Error Message]
```

---

## 📈 Performance Monitoring

```mermaid
flowchart TD
    A[Query Start] --> B[Start Timer]
    B --> C[Process Query]
    C --> D[End Timer]
    D --> E[Log Metrics]
    E --> F[Update Stats]
    F --> G[Check Thresholds]
    G --> H{Performance OK?}
    H -->|Yes| I[Continue]
    H -->|No| J[Alert Admin]
    
    I --> K[Query Complete]
    J --> K
```

---

*These diagrams provide a comprehensive visual representation of the MySQL Agent System's workflows and processes.*
