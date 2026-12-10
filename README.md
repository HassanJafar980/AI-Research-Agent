# AI Research Agent

A tool-using AI Research Agent built with LangChain, LangGraph, Gemini, and Google Serper API. It searches the web, fetches full page content, summarises findings, and produces source-cited research reports within a strict step budget.

## Features
- **3 Distinct Tools:** `web_search` (Google Serper), `fetch_page` (Requests + BeautifulSoup), and `summarise` (Gemini).
- **Hard Step Budget:** Enforces `recursion_limit=16` with `GraphRecursionError` handling to prevent infinite loops.
- **Traceable Citations:** Every factual claim is backed by the exact URL fetched during research.
- **Graceful Error Handling:** Handles invalid URLs, request timeouts, and empty responses without crashing.

## Setup & Installation
1. Clone the repository:
   ```bash
   git clone [https://github.com/HassanJafar980/AI-Research-Agent.git](https://github.com/HassanJafar980/AI-Research-Agent.git)
   cd AI-Research-Agent

---

## Example Runs

### Example 1
**Question:** `What are the latest breakthroughs in solid-state batteries in 2026?`

**Output:**
> [========== RESEARCH REPORT ==========

The year **2026** represents a crucial inflection point for solid-state and semi-solid-state battery technology, shifting from long-term laboratory research into early pilot manufacturing lines, small-batch commercialization, and targeted vehicle testing. 

The latest developments, breakthroughs, and marketplace realities in 2026 include:

### 1. Semi-Solid vs. True All-Solid-State Realities
* **The Distinction:** Industry analysts emphasize that while 2026 is widely heralded as the first year of volume deployment for **semi-solid-state** (or hybrid liquid-solid electrolyte) batteries, **true all-solid-state** batteries are just beginning early targeted operational trials and limited prototype vehicle testing.
* **Adoption Pace:** Major battery suppliers like CATL have noted that while momentum is accelerating, true mass-market all-solid-state technology for everyday consumer electric vehicles (EVs) will scale more gradually, with small-scale production anticipated around 2027 and broader scaling tracking into the late 2020s and early 2030s.

### 2. Key OEM and Supplier Breakthroughs
* **GAC Group & Greater Bay Technology:**
 GAC completed a dedicated pilot production line for automotive-grade all-solid-state batteries exceeding 60 Ah capacity. The company successfully rolled out its initial "A-sample" all-solid-state cells, showcasing energy densities between **260–500 Wh/kg**. GAC plans to begin prototype vehicle testing with these batteries, integrating them into high-end *Hyper*-branded EV models.
* **Samsung Electro-Mechanics:** Samsung Electro-Mechanics has progressed its solid-state battery initiatives toward initial production targets set for the mid-to-late 2020s, focusing heavily on miniaturized and high-performance applications.

### 3. Performance Improvements & Energy Density Leaps
* **Higher Energy Density:** Next-generation designs entering production or advanced testing in 2026 are targeting an energy density range of **400–500 Wh/kg** (with laboratory iterations eyeing up to 600 Wh/kg). This marks a substantial leap over conventional lithium-ion batteries, which generally sit at lower energy thresholds.
* **Range & Safety:** By replacing volatile liquid electrolytes with solid-state alternatives, these new cells are designed to dramatically lower fire risks (enhancing safety) while packing significantly more energy into smaller footprints, resolving major consumer hurdles for electric vehicles.

***

*Note: While 2026 brings tangible manufacturing milestones and high-end vehicle testing, full market-wide saturation for affordable, true all-solid-state electric vehicles remains a multi-year process as manufacturing processes and solid-solid interface physics are fine-tuned.*

========== RESEARCH COMPLETED ==========]

---

### Example 2
**Question:** `How does LangGraph handle cyclic state machines and human-in-the-loop workflows?`

**Output:**
> [========== RESEARCH REPORT ==========

LangGraph is an orchestration framework built specifically to handle **stateful, multi-agent, and cyclic workflows** (state machines) alongside **human-in-the-loop (HITL)** interactions. Traditional Directed Acyclic Graph (DAG) frameworks struggle with scenarios where an agent must loop, retry tasks, or wait indefinitely for external inputs. LangGraph treats these requirements as first-class primitives.

---

### 1. How LangGraph Handles Cyclic State Machines

Unlike traditional pipelines that flow strictly from start to finish, LangGraph models agent workflows as graphs consisting of **Nodes** (representing functions or actions, such as an LLM call or a tool execution), **Edges** (defining pathways), and a shared **State**. 

* **Native Support for Cycles:** LangGraph explicitly supports cycles (loops) in graph topology. This allows agents to perform iterative loops, such as generating an answer, evaluating it, and looping back to correct errors or retry failed tool calls until a stopping condition is met.
* **Conditional Branching and Routing:** Edges can be conditional (using custom routing functions or router nodes). Depending on the current shared state, the graph can dynamically decide whether to transition to a completion node, repeat a step, or enter a specialized error-handling state machine.
* **State Management:** Every node reads from and writes updates to a central, typed state dictionary or schema. This explicit state schema guarantees that data passing through cycles remains consistent and trackable across iterations.

---

### 2. How LangGraph Handles Human-in-the-Loop Workflows

Human-in-the-loop patterns—such as approving a tool call, editing agent parameters, reviewing generated text, or supplying missing data—are deeply integrated into LangGraph’s architecture using **Persistence (Checkpointers)** and **Interrupt Mechanisms**.

#### A. The Mandatory Role of Checkpointers
Human-in-the-loop requires state persistence because the graph execution must pause, potentially for hours or days, and later resume without losing context. 
* LangGraph uses **Checkpointers** (such as `MemorySaver` for local testing or persistent backends like SQLite and PostgreSQL) to snapshot the graph’s state after every node execution.

#### B. Interruption Patterns (`interrupt` and Breakpoints)
LangGraph provides robust ways to pause graph execution and await external human intervention:
1. **The `interrupt()` Function:** Within a node (often right before a sensitive action like executing a database query or sending an email), calling `interrupt()` pauses execution and surfaces a value or prompt to the client application. Under the hood, LangGraph persists the state via the checkpointer.
2. **Compile-Time Breakpoints (`interrupt_before` / `interrupt_after`):** When compiling a graph, developers can specify that execution should automatically halt *before* or *after* specific nodes run (e.g., halting right before a `tools` node executes). 

#### C. Resuming Execution
Once a human reviews the pending state, approves an action, or provides input/corrections:
* The application resumes the graph execution using the thread ID associated with the checkpoint.
* If using the `interrupt()` pattern, the human's response is passed back into the graph when resuming, allowing the workflow to pick up precisely where it left off with updated state data.

---

### Summary of Architectural Synergy

| Challenge | Traditional DAG Pipelines | LangGraph Approach |
| :--- | :--- | :--- |
| **Loops & Iterations** | Impossible or requires complex nested orchestration. | Native **cyclic graph support** allowing iterative refinement and retries. |
| **Pausing for Humans** | Requires shutting down workers, custom database polling, or state rebuilding. | **Checkpointer-backed persistence** combined with `interrupt()` or compile-time breakpoints. |
| **Resuming Workflows** | Difficult to resume mid-task without manual state injection. | Seamless **thread-based resuming** that loads snapshots and feeds human feedback back into the state machine. |

========== RESEARCH COMPLETED ==========]

---

### Example 3
**Question:** `What are the main causes and current global impact of coral bleaching?`

**Output:**
> [========== RESEARCH REPORT ==========

# Coral Bleaching: Main Causes and Current Global Impact

Coral bleaching is a critical ecological crisis affecting marine environments worldwide. When corals are stressed by changes in environmental conditions, they react by expelling the microscopic symbiotic algae (zooxanthellae) living within their tissues. These algae provide corals with the majority of their food through photosynthesis and give them their vibrant colors. Without them, the coral turns completely white ("bleached") and vulnerable to starvation and disease.

---

## **Main Causes of Coral Bleaching**

1. **Ocean Warming and Climate Change:** 
   Climate change is universally recognized as the primary threat to coral reefs. Unusually warm water temperatures—even anomalies of just 1°C to 2°C above normal summer maximums—trigger severe heat stress, which is the leading catalyst for mass bleaching events.
2. **Marine Heatwaves:** 
   Prolonged periods of exceptionally warm ocean temperatures have grown increasingly frequent and intense due to global warming, preventing corals from recovering between stress events.
3. **Other Environmental Stressors:**
   * **High Solar Irradiance / UV Radiation:** Intense sunlight combined with high temperatures amplifies damage to the coral's photosynthetic system.
   * **Pollution and Runoff:** Nutrient pollution (e.g., from agricultural runoff and sewage) and coastal development degrade water quality and increase biological stress.
   * **Changes in Water Chemistry:** Ocean acidification, driven by the absorption of excess carbon dioxide ($\text{CO}_2$), lowers seawater pH and reduces corals' ability to build and maintain their calcium carbonate skeletons.

---

## **Current Global Impact**

Coral bleaching has escalated from localized incidents into a systemic, global crisis. 

* **The Fourth Global Coral Bleaching Event:** 
  The National Oceanic and Atmospheric Administration (NOAA) and international reef-monitoring partners confirmed the **fourth global coral bleaching event**, which spanned from early 2023 through late 2025. Data indicates it is the most extensive and destructive mass bleaching event on record.
* **Widespread Geographic Extent:** 
  Bleaching-level heat stress has impacted approximately **84% to 84.4% of the world's coral reef area** across all major ocean basins (the Atlantic, Pacific, and Indian Oceans), affecting coral ecosystems in nearly 98 countries and territories. Severe damage has been extensively documented in key regions like the Great Barrier Reef, the wider Caribbean, parts of the Indian Ocean, and the Pacific.
* **Ecological Degradation and Mortality:** 
  While mild bleaching can sometimes be reversed if water temperatures cool down quickly enough, prolonged or severe heat stress leads to mass coral mortality. The loss of live coral disrupts the foundational habitat for thousands of marine species, leading to steep declines in marine biodiversity.
* **Socioeconomic and Livelihood Consequences:** 
  Coral reefs are vital to human societies. The widespread die-off of reefs severely impacts:
  * **Food Security:** Millions of people worldwide depend directly on reef fisheries for daily sustenance.
  * **Coastal Protection:** Healthy reefs act as natural buffers, protecting fragile coastlines and communities from the destructive energy of waves, storms, and erosion.
  * **Economies and Tourism:** Billions of dollars in local and global revenue generated by marine tourism, diving industries, and coastal economies face severe, long-term threats. 

Without aggressive, coordinated global action to curb greenhouse gas emissions and reduce local stressors, scientists warn that future mass bleaching events will continue to threaten the survival of coral reef ecosystems worldwide.

========== RESEARCH COMPLETED ==========]