---
title: "Adapter vs Decorator vs Proxy vs Facade"
description: "How wrappers that look alike differ: Adapter, Decorator, Proxy, Facade and Bridge, with a table for choosing."
---

# Adapter vs Decorator vs Proxy vs Facade

Adapter, Decorator, Proxy and Facade have the same shape: an object holds another one and forwards calls. What makes them different is their **purpose**:

| Pattern | Interface of the wrapper | Why wrap | How many objects inside | Who creates the inner object |
|---|---|---|---|---|
| **Adapter** | **different** from the wrapped object's | to make incompatible interfaces work together | one | usually passed in from outside |
| **Decorator** | **the same** | to **add** behavior; wrappers form a chain | one (in a chain, one in each) | the client, at run time |
| **Proxy** | **the same** | to **control access**: cache, permissions, laziness | one | often the proxy itself |
| **Facade** | **new and simpler** | to hide complexity | **many** (a subsystem) | the facade itself |
| **Bridge** | — | to separate two axes of change | one (the implementation) | passed in from outside |
| **Composite** | the same as the children's | to work with a tree in a uniform way | many (the children) | the client builds the tree |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q1{"wrapping<br>several classes?"}
    Q2{"does the interface<br>change?"}
    Q3{"adding behavior<br>or controlling access?"}
    FA["Facade"]
    AD["Adapter"]
    DE["Decorator"]
    PR["Proxy"]
    Q1 -- yes --> FA
    Q1 -- no --> Q2
    Q2 -- yes --> AD
    Q2 -- no --> Q3
    Q3 -- adding --> DE
    Q3 -- controlling --> PR

    class Q1,Q2,Q3 decision
    class FA,AD,DE,PR success
```

<!-- links -->

## Related pages and links

- **In this book:** [Adapter pattern in Python](adapter.md) · [Decorator pattern in Python](decorator.md) · [Proxy pattern in Python](proxy.md) · [How to choose a design pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Decorator — record a successful quote](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_decorator/)
