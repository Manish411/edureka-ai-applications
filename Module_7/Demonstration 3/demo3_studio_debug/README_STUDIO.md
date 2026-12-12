# Demo 3 — Debugging & Visualising in LangGraph Studio

## 1. Export a diagram
```bash
python export_diagram.py     # prints Mermaid + writes graph.mmd (and graph.png if online)
```

## 2. Open LangGraph Studio
```bash
pip install "langgraph-cli[inmem]"
langgraph dev
```
`langgraph dev` reads `langgraph.json`, loads the `shopease_triage` graph, and
prints a local API URL plus a LangGraph Studio link. In Studio you can submit a
message, watch execution move node-to-node, inspect the state at each step, and
replay from any node to see which branch a misclassification took.

The graph is exposed as the module-level object `graph` in `triage_graph.py`,
which is exactly what `langgraph.json` points at.
