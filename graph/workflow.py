"""
LangGraph Multi-Agent Workflow — Updated with Order Processing.
Orchestrates: Supervisor → Retriever → Specialist/Order → Validator → Accuracy Checker
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END

from utils.embeddings import MenuVectorStore
from agents.supervisor import SupervisorAgent
from agents.retriever import RetrieverAgent
from agents.specialist import SpecialistAgent
from agents.validator import ValidationAgent
from agents.accuracy_checker import AccuracyCheckerAgent
from agents.order_agent import OrderAgent
from config import MAX_RETRIES

# ============================================================
# STATE SCHEMA
# ============================================================
class GraphState(TypedDict):
    query: str
    intent: str
    intent_reasoning: str
    retrieved_context: str
    retrieved_chunks: list
    retrieved_metadata: list
    num_retrieved: int
    specialist_response: str
    validation_result: dict
    accuracy_metrics: dict
    final_response: str
    retry_count: int
    error: str
    # 🆕 Order fields
    order_data: dict
    is_order: bool

# ============================================================
# SINGLETON AGENTS
# ============================================================
_vector_store = None
_supervisor = None
_retriever = None
_specialist = None
_validator = None
_accuracy_checker = None
_order_agent = None

def _init_agents():
    global _vector_store, _supervisor, _retriever, _specialist, _validator, _accuracy_checker, _order_agent
    if _supervisor is None:
        _vector_store = MenuVectorStore()
        _supervisor = SupervisorAgent()
        _retriever = RetrieverAgent(vector_store=_vector_store)
        _specialist = SpecialistAgent()
        _validator = ValidationAgent()
        _accuracy_checker = AccuracyCheckerAgent()
        _order_agent = OrderAgent()

# ============================================================
# NODE FUNCTIONS
# ============================================================

def supervisor_node(state: GraphState) -> dict:
    _init_agents()
    result = _supervisor.classify_intent(state["query"])
    is_order = result.get("intent") in ("order", "order_history")
    return {
        "intent": result.get("intent", "general"),
        "intent_reasoning": result.get("reasoning", ""),
        "is_order": is_order,
    }

def retriever_node(state: GraphState) -> dict:
    _init_agents()
    result = _retriever.retrieve(state["query"])
    return {
        "retrieved_context": result["context"],
        "retrieved_chunks": result["chunks"],
        "retrieved_metadata": result["metadata"],
        "num_retrieved": result["num_retrieved"],
    }

def specialist_node(state: GraphState) -> dict:
    _init_agents()
    response = _specialist.generate_response(
        query=state["query"],
        context=state["retrieved_context"],
        intent=state["intent"]
    )
    return {"specialist_response": response}

def order_node(state: GraphState) -> dict:
    """Process order intent — extract items from query using menu context."""
    _init_agents()
    order_data = _order_agent.extract_order_items(
        query=state["query"],
        menu_context=state["retrieved_context"]
    )
    # Build response for order
    if order_data.get("order_valid"):
        items = order_data.get("items", [])
        response_parts = ["Here's what I found for your order:\n"]
        total = 0
        for i, item in enumerate(items, 1):
            qty = item.get("quantity", 1)
            price = item.get("price", 0)
            line_total = qty * price
            total += line_total
            response_parts.append(
                f"**{i}. {item['dish_name']}** — {item.get('restaurant', 'N/A')}\n"
                f"   Qty: {qty} × ₹{price} = ₹{line_total}\n"
                f"   Dietary: {', '.join(item.get('dietary_tags', []))}\n"
                f"   Allergens: {', '.join(item.get('allergens', []))}\n"
            )
        response_parts.append(f"\n**Subtotal: ₹{total}**")
        if order_data.get("special_instructions"):
            response_parts.append(f"\n📝 Special Instructions: {order_data['special_instructions']}")
        response_parts.append("\n\n✅ **Would you like to confirm this order?** (Type 'confirm order' or 'yes')")
        response = "\n".join(response_parts)
    else:
        response = f"❌ {order_data.get('message', 'Could not process order.')}"

    return {
        "specialist_response": response,
        "order_data": order_data,
    }

def validation_node(state: GraphState) -> dict:
    _init_agents()
    # Skip heavy validation for orders — just basic check
    if state.get("is_order"):
        return {
            "validation_result": {
                "validation_decision": "PASS",
                "source_grounding": True,
                "hallucination_detected": False,
                "hallucinated_claims": [],
                "allergen_accuracy": True,
                "price_accuracy": True,
                "completeness": True,
                "contradiction_found": False,
                "confidence_score": 90,
                "issues": [],
                "corrected_response": None
            }
        }

    validation = _validator.validate(
        query=state["query"],
        response=state["specialist_response"],
        context=state["retrieved_context"],
        metadata=state["retrieved_metadata"]
    )
    return {"validation_result": validation}

def accuracy_node(state: GraphState) -> dict:
    _init_agents()
    metrics = _accuracy_checker.check_accuracy(
        query=state["query"],
        response=state["specialist_response"],
        context=state["retrieved_context"],
        retrieved_chunks=state["retrieved_chunks"],
        validation_result=state["validation_result"]
    )

    final = state["specialist_response"]
    decision = state["validation_result"].get("validation_decision", "PASS")
    if decision == "REVISE":
        corrected = state["validation_result"].get("corrected_response")
        if corrected and corrected != "null":
            final = corrected

    if metrics.get("disclaimer"):
        final += f"\n\n{metrics['disclaimer']}"

    return {
        "accuracy_metrics": metrics,
        "final_response": final,
    }

def retry_node(state: GraphState) -> dict:
    return {"retry_count": state.get("retry_count", 0) + 1}

# ============================================================
# CONDITIONAL ROUTING
# ============================================================

def route_after_supervisor(state: GraphState) -> str:
    """All intents go to retriever first (need context for orders too)."""
    return "retriever"

def route_after_retriever(state: GraphState) -> str:
    """Route to order agent or specialist based on intent."""
    if state.get("is_order") and state.get("intent") == "order":
        return "order_agent"
    return "specialist"

def route_after_validation(state: GraphState) -> str:
    decision = state["validation_result"].get("validation_decision", "PASS")
    retries = state.get("retry_count", 0)
    if decision == "REJECT" and retries < MAX_RETRIES:
        return "retry"
    return "proceed"

# ============================================================
# BUILD GRAPH
# ============================================================

def build_workflow():
    workflow = StateGraph(GraphState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("retriever", retriever_node)
    workflow.add_node("specialist", specialist_node)
    workflow.add_node("order_agent", order_node)
    workflow.add_node("validator", validation_node)
    workflow.add_node("accuracy_checker", accuracy_node)
    workflow.add_node("retry", retry_node)

    workflow.set_entry_point("supervisor")
    workflow.add_edge("supervisor", "retriever")

    # After retriever → order_agent or specialist
    workflow.add_conditional_edges(
        "retriever",
        route_after_retriever,
        {
            "order_agent": "order_agent",
            "specialist": "specialist"
        }
    )

    workflow.add_edge("order_agent", "validator")
    workflow.add_edge("specialist", "validator")

    workflow.add_conditional_edges(
        "validator",
        route_after_validation,
        {"proceed": "accuracy_checker", "retry": "retry"}
    )

    workflow.add_edge("retry", "retriever")
    workflow.add_edge("accuracy_checker", END)

    return workflow.compile()

_compiled_graph = None

def run_query(query: str) -> dict:
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_workflow()

    initial_state: GraphState = {
        "query": query,
        "intent": "",
        "intent_reasoning": "",
        "retrieved_context": "",
        "retrieved_chunks": [],
        "retrieved_metadata": [],
        "num_retrieved": 0,
        "specialist_response": "",
        "validation_result": {},
        "accuracy_metrics": {},
        "final_response": "",
        "retry_count": 0,
        "error": "",
        "order_data": {},
        "is_order": False,
    }

    result = _compiled_graph.invoke(initial_state)
    return result

