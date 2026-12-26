# MCP Architecture: Beginner View

```mermaid
flowchart LR
    U[You<br/>ask for something] --> H

    subgraph HOST[AI application / MCP host]
        H[Chat window]
        M[AI model<br/>understands the request<br/>chooses a suitable capability]
        C[MCP client<br/>connects, discovers tools,<br/>and routes calls]
        H <--> M
        M <--> C
    end

    subgraph SERVER[MCP server<br/>a program or service; local or remote]
        S[MCP interface<br/>offers tools and resources]
        D[Tool descriptions<br/>names and required inputs]
        A[Permission and input checks]
        S --- D
        S --> A
    end

    C <-->|1. Discover list<br/>2. Send selected call<br/>5. Return result| S

    subgraph BACKEND[What does the actual work or holds the data]
        B[Existing API, database,<br/>files, or server code]
    end

    A -->|3. If allowed, perform the work| B
    B -->|4. Result| A

    N[The MCP server may wrap an existing service<br/>or provide a simple capability itself] -.-> SERVER
```

## Follow one request through the diagram

1. **You ask:** “Compare the weather in Nairobi and Oslo.”
2. **The AI application** has a client that asks the MCP server what it can do. The server returns its tool and resource descriptions.
3. **The AI model** uses those descriptions to choose a suitable capability and provide its inputs.
4. **The MCP client** sends that call to the MCP server.
5. **The MCP server checks** that the request is valid and permitted, then runs its code or calls another system, such as a weather API.
6. **The result returns** through the MCP server and client to the AI application, which explains it to you.

## The confusing word: “server”

“Server” means the program’s role: it responds to a client’s requests. It does **not** have to be a separate physical machine. It can be a small program running on your computer, or a service hosted elsewhere.

## What MCP does and does not do

- MCP gives the AI application and server a shared way to discover and request capabilities.
- The server defines and describes the tools and resources it offers.
- The server may call an existing API, database, or file system to do the actual work.
- MCP does not create the tools by itself, guarantee the model picked the right one, or automatically grant every user permission.
- One AI application can connect to several MCP servers. A server can serve multiple applications if it is set up and authorized to do so.
