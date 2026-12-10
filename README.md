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
> ========== RESEARCH REPORT ==========

The year 2026 marks a significant turning point for solid-state and semi-solid-state battery technology, shifting from prolonged laboratory research and concept stages into scalable commercial production and real-world deployment [1, 4]. 

Key breakthroughs and milestones in solid-state batteries include:

### 1. ProLogium’s "Superfluidized" All-Inorganic Solid-State Battery
At CES 2026, ProLogium unveiled its proprietary **Superfluidized All-Inorganic Solid-State Lithium Ceramic Battery** platform, addressing long-standing manufacturing and performance hurdles [6]. 
* **Innovative Architecture:** The system combines a superfluidized all-inorganic solid-state electrolyte, an all-ceramic separator, and an all-silicon anode [6]. 
* **High Ionic Conductivity & Density:** It achieves a room-temperature ionic conductivity of 57 mS/cm (roughly 5 times higher than conventional liquid electrolytes and typical sulfide solid-state alternatives) alongside a volumetric energy density of up to 860 Wh/L [6].
* **Ultra-Fast Charging:** The battery platform supports rapid replenishment, charging from 60% to 80% capacity in just 4 to 6 minutes [6].
* **Elimination of External Pressure:** Unlike many early solid-state designs that require heavy external clamping pressure to function properly, this architecture operates effectively without it, substantially reducing overall system weight and complexity [6].
* **Active Safety Mechanism (ASM):** The non-flammable inorganic electrolyte prevents combustible gas releases [6]. Furthermore, under high-temperature or high-voltage stress, the system releases an ASM material that transforms high-risk cathode and anode active materials into stable crystalline structures, mitigating thermal runaway at its root [6].
* **Mass Production Expansion:** Beyond electric vehicles, ProLogium is scaling this technology for applications including humanoid robots, e-bikes, construction machinery, and energy storage systems (ESS) [6], alongside laying the ground for its mass-production gigafactory in Dunkirk, France, which breaks ground in 2026 [6].

### 2. Commercialization in Consumer Electronics & Mobility
Solid-state and semi-solid solutions are also entering everyday consumer products [1, 2]. 
* **Ultraslim Devices:** Companies like Better Mobile Xperience (BMX) showcased products such as the **SolidSafe Air** power bank at CES 2026 [2, 3, 5]. Utilizing semi-solid-state architecture, it achieved a profile as thin as 6.8mm for a 5,000mAh Qi2/MagSafe-compatible portable charger, highlighting how safety and stability benefits are making their way to mobile accessories [5].
* **Broader Industry Adoption:** Industry analysts note that various semi-solid and solid-state alternatives are actively transitioning from high-end niches into consumer devices, e-bikes, and early electric vehicle integrations [1, 4].

---

## Sources

[1] New Battery Technologies 2026 Are Changing The Industry. Here's How - https://eleport.com/new-battery-technologies/  
[2] The Most Controversial Battery at CES 2026 - https://www.youtube.com/watch?v=Kt4c0o_3eyY&vl=en  
[3] Solid-state batteries turn heads at CES 2026 - https://ceramics.org/ceramic-tech-today/ces-2026-solid-state-batteries/  
[4] Solid-State Batteries 2026: Reaching Commercial Use - https://to7motor.com/solid-state-batteries-2026-commercial-reality  
[5] SolidSafe BMX Air Semi-Solid Power Bank, 5000mAh Qi2 (Black) - https://www.amazon.com/SolidSafe-Semi-Solid-MagSafe-Compatible-5000mAh/dp/B0GK29FRZ9  
[6] ProLogium Marks 20th Anniversary at CES 2026, Unveils Breakthrough Superfluidized all Inorganic Solid-State Battery Results - https://prologium.com/prologium-marks-20th-anniversary-at-ces-2026-unveils-breakthrough-superfluidized-all-inorganic-solid-state-battery-results/

========== RESEARCH COMPLETED ==========]
---

### Example 2
**Question:** `How does LangGraph handle cyclic state machines and human-in-the-loop workflows?`

**Output:**
> [========== RESEARCH REPORT ==========

LangGraph is an orchestration framework built specifically to handle stateful, long-running, and cyclic agent architectures [1, 4]. By modeling agent workflows as state machines (graphs consisting of nodes, edges, and a shared state schema), LangGraph natively addresses the limitations of traditional Directed Acyclic Graph (DAG) frameworks, allowing loops (cycles) and seamless human intervention [1, 5, 7].

---

### 1. Handling Cyclic State Machines

Traditional LLM orchestration tools are often structured as DAGs (Directed Acyclic Graphs), meaning execution flows strictly forward from a start node to an end node. However, complex agentic behaviors—such as the classic **ReAct (Reason + Act)** pattern—require repetition, looping, and self-correction (e.g., *Agent generates code $\rightarrow$ Code throws error $\rightarrow$ Agent reads error $\rightarrow$ Agent fixes code*).

LangGraph addresses this by design:
* **Finite State Machine (FSM) Paradigm:** LangGraph treats workflows as graph-based state machines where a central schema represents the state snapshot of the application at any given time [5, 7].
* **Cyclic Edges:** Nodes can point backward. Conditional edges can evaluate the current state and decide whether to route the workflow to a finishing node or loop back to an execution node (e.g., sending a tool's output back to the LLM node for further processing).
* **State Management & Reducers:** As cycles execute, updates are appended or merged into the global state using defined state schemas and reducers, preventing state corruption across multi-turn loops.

---

### 2. Human-in-the-Loop (HITL) Workflows

Because cyclic agent systems can run autonomously and potentially execute sensitive actions (such as making database mutations, sending emails, or running unverified code), human oversight is critical [2, 3]. LangGraph implements human-in-the-loop workflows through a combination of **Checkpointers**, **Breakpoints**, and **Interrupts** [2, 4, 6].

#### A. Persistence and Checkpointing
* LangGraph requires a **checkpointer** (such as memory-based or database-backed checkpointers) to function with HITL [2]. 
* After every single node execution, the checkpointer automatically saves a snapshot of the graph's state (including memory, variables, and step history) [6, 7]. 
* This makes the execution state fully serializable, enabling long-running workflows to pause and resume across hours, days, or external user interactions [4, 6].

#### B. Breakpoints (Static Interruption)
* Developers can configure **breakpoints** statically before or after specific nodes execute (e.g., using `interrupt_before` or `interrupt_after`) [4, 6].
* When the graph reaches a designated node, execution pauses automatically before processing that node [4, 6]. 
* The system yields control back to the application, allowing a human reviewer to inspect the current state.

#### C. Dynamic Interrupts
* LangGraph provides an explicit `interrupt()` function that allows agents to pause dynamically during runtime [4, data]. 
* If an agent decides to perform an action requiring approval (e.g., calling a restricted tool), the workflow can trigger an interrupt, presenting the proposed action to a human interface [2, 4].

#### D. Review, Modification, and Resuming
Once paused via a breakpoint or interrupt, a human user can perform several operations before the graph resumes [5]:
1. **Approve:** Allow the graph to proceed down the existing path without changes.
2. **Modify State:** Directly edit values inside the graph state snapshot (e.g., correcting an LLM's flawed SQL query or altering an argument passed to a tool).
3. **Reject / Redirect:** Alter the flow or inject feedback into the state, forcing the cyclic machine to loop back, re-prompt the LLM, and try a different strategy.
4. **Resume (`Command` / Resume API):** Execution restarts seamlessly from the exact checkpoint using the updated state [4, 6].

---

### Summary of the Flow
1. **Cyclic Execution:** The agent loop runs iteratively (Node A $\rightarrow$ Node B $\rightarrow$ Conditional check $\rightarrow$ loops back to Node A) [1, 5, 7].
2. **State Checkpointing:** Every transition saves a durable snapshot via the checkpointer [6, 7].
3. **Interruption:** A breakpoint or dynamic `interrupt()` pauses execution prior to a critical node [4, 6].
4. **Human Oversight:** A human reviews, approves, or modifies the state data [2, 5].
5. **Resumption:** The state machine resumes its cycle from the saved checkpoint with the human-adjusted inputs [4, 6].

---

## Sources
[1] LangGraph - https://www.launch
.com/blog/langgraph (Note: see also https://www.langchain.com/blog/langgraph)
[2] Human-in-the-loop - Docs by LangChain - https://docs.langchain.com/oss/python/langchain/human-in-the-loop
[3] Building a 'Human-in-the-Loop' Approval Gate for Autonomous Agents - https://machinelearningmastery.com/building-a-human-in-the-loop-approval-gate-for-autonomous-agents/
[4] Interrupts - Docs by LangChain - https://docs.langchain.com/oss/python/langgraph/interrupts
[5] What Is LangGraph? State, Agents & Production Use Cases 2026 - https://atlan.com/know/ai-agent/ai-agent-memory/what-is-langgraph/
[6] Making it easier to build human-in-the-loop agents with interrupt - https://www.langchain.com/blog/making-it-easier-to-build-human-in-the-loop-agents-with-interrupt
[7] Mastering LangGraph: The Backbone of Stateful Multi-Agent AI - https://pub.towardsai.net/mastering-langgraph-the-backbone-of-stateful-multi-agent-ai-0424500a510b

========== RESEARCH COMPLETED ==========]

---

### Example 3
**Question:** `What are the main causes and current global impact of coral bleaching?`

**Output:**
> [========== RESEARCH REPORT ==========

# Causes and Current Global Impact of Coral Bleaching

Coral bleaching is a severe ecological crisis affecting marine ecosystems worldwide [4]. It occurs when corals are subjected to environmental stress, prompting them to expel the microscopic symbiotic algae (*zooxanthellae*) that live within their tissues [5]. These algae provide corals with their vibrant colors and serve as their primary food source through photosynthesis [5]. When the algae are expelled, the coral turns completely white [5]. While bleached coral is not immediately dead, it loses its main source of nourishment, becomes highly vulnerable to disease, and will die if the stress is prolonged [5].

---

## Main Causes of Coral Bleaching

While coral bleaching can be triggered by several environmental factors, rising temperatures driven by global climate change represent the overwhelming primary driver [1, 5].

1. **Increased Ocean Temperatures (The Leading Cause):** Global climate change and carbon pollution have led to sustained increases in global ocean temperatures [2, 4]. Even small anomalies in temperature over a prolonged period can trigger mass bleaching events [5].
2. **Overexposure to Sunlight:** High solar irradiance, particularly when combined with elevated water temperatures, intensifies thermal stress and contributes heavily to bleaching in shallow-water corals [5].
3. **Runoff and Pollution:** Storm-generated precipitation can rapidly dilute ocean water salinity, while coastal runoff carries pollutants, agricultural chemicals, and sediments that stress near-shore corals [5].
4. **Extreme Low Tides:** Abnormally low tides can expose shallow-water corals directly to the air and intense sun, causing rapid bleaching [5].
5. **Extreme Cold Water:** Though less common than warming events, sudden and severe drops in water temperature can also shock corals and trigger bleaching [5].

---

## Current Global Impact

Coral bleaching has escalated from localized incidents into an unprecedented global crisis [4]:

* **The Fourth Global Bleaching Event:** NOAA and the International Coral Reef Initiative (ICRI) confirmed that the world experienced its **fourth global mass coral bleaching event**, which spanned from 2023 through 2025 [3, 7]. 
* **Widespread Geographic Extent:** Unprecedented ocean heat stress has affected an overwhelming majority of the world's coral reefs across both the Northern and Southern Hemispheres [3, 7]. According to recent scientific assessments, a vast majority (up to 84% in some metrics) of global reef areas have faced heat stress levels capable of causing bleaching [3].
* **Cascading Ecological and Socioeconomic Consequences:** 
  * **Loss of Marine Biodiversity:** Coral reefs act as the "rainforests of the sea," supporting roughly 25% of all marine life. Mass mortality from bleaching destroys critical habitats for thousands of species of fish, invertebrates, and plants.
  * **Threats to Human Livelihoods:** Millions of people worldwide depend on coral reefs for food security, coastal protection from storms and erosion, and economic revenue generated through tourism and fisheries. Widespread reef collapse severely impacts these communities.

---

## Sources

[1] What is coral bleaching? - https://oceanservice.noaa.gov/facts/coral_bleach.html  
[2] Coral Bleaching: Causes, Impacts, And Solutions | WWF - https://www.worldwildlife.org/resources/explainers/everything-you-need-to-know-about-coral-bleachingand-how-we-can-stop-it/  
[3] What causes coral bleaching? Here's how it threatens ocean and human life - https://www.nationalgeographic.com/environment/article/coral-bleaching-causes-impacts  
[4] What is Coral Bleaching and What Causes It - Fight For Our Reef - https://www.marineconservation.org.au/coral-bleaching/  
[5] Climate Impact: Coral Bleaching - https://pi-casc.soest.hawaii.edu/climate-science/climate-impact-coral-bleaching/  
[6] The Fourth Global Coral Bleaching Event | ICRI - https://icriforum.org/4gbe/  
[7] Top Takeaways from the World's Fourth Mass Coral Bleaching Event - https://coral.org/blog/top-takeaways-from-the-worlds-fourth-mass-coral-bleaching-event/

========== RESEARCH COMPLETED ==========]

Note: Updated web_search tool and system prompt after the demo recording to include full source URLs and inline citations."
